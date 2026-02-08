# 引典项目 - Claude 开发备忘录

本文档记录开发过程中遇到的错误和解决方案，避免重复犯错。

---

## 2026-02-03: 匹配流程无结果问题

### 问题现象
用户运行完整处理流程后，显示"处理完成"但匹配结果为 0。

### 根本原因
**两个相关问题**：

#### 1. 文档状态未重置
- 文档在首次处理后被标记为 `status=completed`
- 后续运行时，`run_extract()` 只处理 `status=pending` 的文档
- 如果用户清理了缓存（images/ocr 目录为空）但文档状态仍为 `completed`，pipeline 会跳过所有文档
- 结果：pipeline "成功"完成，但实际上什么都没处理

**关键代码问题** (`core/pipeline.py`):
```python
# run_extract() 中的过滤逻辑
pending_docs = [d for d in all_docs if d.status == DocumentStatus.PENDING]
# 如果所有文档都是 completed，pending_docs 为空，循环不执行
for doc in pending_docs:
    # 处理逻辑...
return True  # 即使没处理任何文档也返回 True
```

#### 2. 循环导入问题
- `core/__init__.py` 导入了 `pipeline`
- `pipeline.py` 导入 `models.project`
- `models/project.py` 导入 `core.logging_config`
- 形成循环：`core` → `pipeline` → `models.project` → `core`

### 解决方案

#### 修复 1: 在 pipeline 开始时重置文档状态 (`core/pipeline.py`)
```python
def run_full_pipeline(self) -> bool:
    # ...
    all_docs = self.doc_manager.get_all_documents()

    if not all_docs:
        logger.warning("没有文档需要处理")
        return False

    # 重置所有文档状态为 PENDING，确保重新处理
    logger.info(f"重置 {len(all_docs)} 个文档状态为 PENDING")
    for doc in all_docs:
        if doc.status != DocumentStatus.PENDING:
            doc.status = DocumentStatus.PENDING
            doc.processed_at = ""
            self.doc_manager.update_document(doc)
    # ...
```

#### 修复 2: 解决循环导入 (`core/__init__.py`)
```python
# 不要在 __init__.py 中导入 pipeline 和 batch_processor
# 用户需要直接导入：
# from core.pipeline import ProcessingPipeline
# from core.batch_processor import BatchProcessor
```

### 教训
1. **状态机设计**：当 pipeline 有多个阶段且每个阶段依赖前一阶段的输出时，要考虑：
   - 状态重置机制
   - 验证前置条件（如目录是否为空）
   - 不要假设 `completed` 状态意味着输出文件存在

2. **循环导入**：在 Python 包的 `__init__.py` 中要谨慎导入有复杂依赖的模块。优先导入基础模块（如 logging），复杂模块让用户直接导入。

3. **调试技巧**：当 pipeline "成功"但没有结果时，检查：
   - 数据库中的文档状态
   - 实际输出目录是否有文件
   - 是否存在"静默跳过"的逻辑

---

## 2026-02-03: PaddleOCR 3.x 大图片 OCR 失败问题

### 问题现象
使用 300 DPI 提取的 PDF 图片（尺寸约 4000x5000），PaddleOCR 3.x 只能识别出零散的字符，无法正常识别文本。

### 根本原因
1. PaddleOCR 3.x 有硬编码的 `max_side_limit = 4000` 像素限制
2. 超过此限制的图片会被自动缩放，但缩放后 OCR 检测效果变差
3. 警告信息：`Resized image size (4075x5025) exceeds max_side_limit of 4000`

### 测试结果
| 图片尺寸 | OCR 效果 |
|---------|---------|
| 4075x5025 (300 DPI) | 只识别出零散字符 |
| 3800x4600 (缩放后) | 效果仍然很差 |
| 2700x3350 (200 DPI) | 识别效果良好 |

### 解决方案
在 `core/ocr_engine.py` 的 `_ocr_with_paddle_new()` 方法中添加预缩放逻辑：

```python
# PaddleOCR 3.x 有 4000 像素的硬编码限制
# 经测试，将大图缩放到约 2700 像素时 OCR 效果最佳
MAX_SIDE = 2800

from PIL import Image
img = Image.open(image_path)
if max(img.size) > MAX_SIDE:
    scale = MAX_SIDE / max(img.size)
    new_size = (int(img.size[0] * scale), int(img.size[1] * scale))
    img_resized = img.resize(new_size, Image.Resampling.LANCZOS)
    # 保存到临时文件后进行 OCR
```

### 教训
1. **第三方库的隐藏限制**：PaddleOCR 3.x 的 4000 像素限制没有在文档中明确说明，只能通过测试发现
2. **缩放目标很重要**：不是缩放到 4000 以下就行，需要测试找到最佳尺寸（约 2700-2800）
3. **日志信息很重要**：警告信息 `exceeds max_side_limit` 是关键线索

---

## 2026-02-04: OCR 缓存失效导致匹配为 0

### 问题现象
代码更新后（添加了大图片缩放逻辑），用户运行处理流程仍然显示 0 匹配结果。

### 根本原因
**三个相关问题**：

#### 1. OCR 缓存没有版本控制
- 旧的 OCR 缓存（没有缩放，质量很差）仍然被使用
- `skip_existing=True` 导致跳过重新处理
- 代码更新后，旧缓存不会自动失效

#### 2. parallel_ocr.py 没有图片缩放逻辑
- `ocr_engine.py` 中添加了缩放逻辑，但 `parallel_ocr.py` 是独立实现的
- 并行 OCR 直接调用 `_ocr_engine.predict()`，没有预缩放
- 导致大图片 OCR 仍然失败

#### 3. 缓存质量检测缺失
- 即使 OCR 结果质量很差（平均置信度 < 0.3），仍然被作为有效缓存使用

### 解决方案

#### 修复 1: 添加 OCR 缓存版本控制 (`core/ocr_engine.py`)
```python
# 缓存版本号 - 当 OCR 逻辑有重大变化时递增
OCR_CACHE_VERSION = 2  # v2: 添加了大图片自动缩放逻辑

# OCR 结果质量阈值
MIN_OCR_CONFIDENCE = 0.3  # 最低平均置信度

# 在 OCRResult.to_dict() 中添加版本信息
def to_dict(self, config_hash: str = "") -> Dict[str, Any]:
    return {
        ...
        "cache_version": OCR_CACHE_VERSION,
        "config_hash": config_hash,
    }

# 在读取缓存时验证
def is_valid_cache(self, expected_config_hash: str = "") -> bool:
    if self.cache_version != OCR_CACHE_VERSION:
        return False  # 版本不匹配，需要重新处理
    if self.get_average_confidence() < MIN_OCR_CONFIDENCE:
        return False  # 质量太差，需要重新处理
    return True
```

#### 修复 2: 在 parallel_ocr.py 中添加图片缩放逻辑
```python
# 在 _process_single_page() 中，调用 predict 之前：
MAX_SIDE = 2800
img = Image.open(task.image_path)
if max(img.size) > MAX_SIDE:
    # 缩放图片到临时文件
    ...
    result = _ocr_engine.predict(temp_resized_path)
```

### 教训
1. **缓存版本控制**：任何有缓存的系统，都需要版本控制机制。当处理逻辑变化时，旧缓存应该自动失效。

2. **代码一致性**：如果有多个模块做相同的事情（如 `ocr_engine.py` 和 `parallel_ocr.py`），确保它们使用相同的逻辑。最好是共享代码而不是复制。

3. **质量检测**：缓存不仅要检查"是否存在"，还要检查"是否有效"。低质量的结果不应该被缓存。

4. **调试技巧**：当怀疑缓存问题时，检查：
   - 缓存文件中的 `cache_version` 字段
   - OCR 结果的平均置信度
   - bbox 坐标是否合理（如果坐标大于预期的缩放后尺寸，说明没有缩放）

---

## 项目结构提醒

- `core/pipeline.py` 和 `core/batch_processor.py` 需要单独导入，不能通过 `from core import ...`
- 主要入口：`main.py`
- UI 主窗口：`ui/main_window_simple.py`
- 处理流程：`ProcessingThread` 调用 `ProcessingPipeline.run_full_pipeline()`

# 遷移指南：將現有代碼遷移到 strings.py

本指南展示如何將 `main_window_v2.py` 等文件中的硬編碼文字遷移到 `ui/strings.py`

---

## 📋 遷移對照表

### 1. 主窗口標題區域

**文件**: `ui/main_window_v2.py`

| 行號 | 原代碼 | 新代碼 |
|-----|-------|-------|
| ~151 | `QLabel("引文智能匹配系统")` | `QLabel(_('main_title'))` |
| ~156 | `QLabel("Ancient Text Citation...")` | `QLabel(_('main_subtitle'))` |
| ~204 | `QPushButton("开始智能匹配")` | `QPushButton(_('btn_start_matching'))` |
| ~246 | `QLabel("支持批量上传...")` | `QLabel(_('status_ready'))` |
| ~271 | `QLabel("引典 - 数字文献学...")` | `QLabel(_('copyright'))` |

### 2. 上傳卡片

**文件**: `ui/main_window_v2.py` (~168-184 行)

```python
# 原代碼:
self.source_card = UploadCard(
    title_en="SOURCE DOCUMENTS",
    title_cn="原典文献",
    subtitle="Original Ancient Texts • 原书",
    accent_color="#DC2626",
    footer_text="Powered by 引典团队"
)

# 新代碼:
self.source_card = UploadCard(
    title_en=_('source_card_title_en'),
    title_cn=_('source_card_title_cn'),
    subtitle=_('source_card_subtitle'),
    accent_color="#DC2626",
    footer_text=_('source_card_footer')
)
```

```python
# 原代碼:
self.target_card = UploadCard(
    title_en="REFERENCE LIBRARY",
    title_cn="古籍典藏",
    subtitle="Classical Text Collection • 文库",
    accent_color="#3B82F6",
    footer_text="Version 2.0 • 2024"
)

# 新代碼:
self.target_card = UploadCard(
    title_en=_('target_card_title_en'),
    title_cn=_('target_card_title_cn'),
    subtitle=_('target_card_subtitle'),
    accent_color="#3B82F6",
    footer_text=_('target_card_footer')
)
```

### 3. 上傳卡片內部文字

**文件**: `ui/components/upload_card.py`

```python
# 導入字符串
from ui.strings import get_string as _

# 在 _create_drop_zone 方法中 (~131 行)
# 原代碼:
self.drop_text = QLabel("拖放PDF到这里")

# 新代碼:
self.drop_text = QLabel(_('drop_hint_main'))

# 原代碼 (~140 行):
hint_label = QLabel("或点击选择文件")

# 新代碼:
hint_label = QLabel(_('drop_hint_sub'))
```

```python
# 在 _update_file_count_label 方法中 (~269 行)
# 原代碼:
count_text = f"{self._file_count} FILE{'S' if self._file_count != 1 else ''}"

# 新代碼:
count_text = _('file_count_label', count=self._file_count)
```

```python
# 在 _update_drop_text 方法中 (~254 行)
# 原代碼:
self.drop_text.setText(f"已添加 {count} 个文件")

# 新代碼:
self.drop_text.setText(_('files_added_count', count=count))
```

### 4. Toast 通知

**文件**: `ui/main_window_v2.py`

```python
# 在 _create_new_project 方法中 (~122 行)
# 原代碼:
self.toast.success(f"已创建新项目: {project_name}")

# 新代碼:
self.toast.success(_('toast_project_created', name=project_name))
```

```python
# 原代碼:
self.toast.error(f"创建项目失败: {str(e)}")

# 新代碼:
self.toast.error(_('toast_project_create_error', message=str(e)))
```

```python
# 在 _open_help_documentation 方法中 (~139 行)
# 原代碼:
self.toast.success("已打开帮助文档")

# 新代碼:
self.toast.success(_('toast_help_opened'))
```

```python
# 原代碼:
self.toast.error(f"无法打开帮助文档: {str(e)}")

# 新代碼:
self.toast.error(_('toast_help_open_error', message=str(e)))
```

```python
# 在 _add_files_to_project 方法中 (~326 行)
# 原代碼:
self.toast.error("项目未初始化，请重启软件")

# 新代碼:
self.toast.error(_('toast_error', message="项目未初始化，请重启软件"))
# 或者添加新的 key
```

```python
# 原代碼:
error_msg = "\n".join(errors[:3])
if len(errors) > 3:
    error_msg += f"\n...等 {len(errors)} 个文件添加失败"
self.toast.warning(f"部分文件添加失败:\n{error_msg}")

# 新代碼:
error_msg = "\n".join(errors[:3])
if len(errors) > 3:
    error_msg += f"\n...等 {len(errors)} 个文件添加失败"
self.toast.warning(_('toast_warning_partial_error', message=error_msg))
```

```python
# 在 _on_start 方法中 (~347 行)
# 原代碼:
self.toast.warning("请先添加原书 PDF 文件")

# 新代碼:
self.toast.warning(_('toast_warning_no_source'))
```

```python
# 原代碼:
self.toast.warning("请先添加古籍库 PDF 文件")

# 新代碼:
self.toast.warning(_('toast_warning_no_target'))
```

```python
# 在 _on_finished 方法中 (~416 行)
# 原代碼:
self.toast.info("处理完成！没有发现匹配结果")

# 新代碼:
self.toast.info(_('toast_no_matches'))
```

```python
# 原代碼:
self.toast.error(f"处理失败: {message}")

# 新代碼:
self.toast.error(_('toast_error', message=message))
```

```python
# 在 _generate_and_open_report 方法中 (~444 行)
# 原代碼:
self.toast.error(f"生成HTML报告时出错: {str(e)}")

# 新代碼:
self.toast.error(_('toast_file_add_error', message=str(e)))
```

### 5. 導航欄

**文件**: `ui/components/navigation_rail.py`

```python
# 導入
from ui.strings import get_string as _

# 在 _init_ui 方法中 (~229 行)
# 原代碼:
home_btn.setToolTip("主页 - 上传和处理文档")

# 新代碼:
home_btn.setToolTip(_('nav_home_tooltip'))
```

```python
# 原代碼 (~238 行):
history_btn.setToolTip("处理历史 (Ctrl+H) - 查看所有项目和记录")

# 新代碼:
history_btn.setToolTip(_('nav_history_tooltip'))
```

```python
# 原代碼 (~247 行):
settings_btn.setToolTip("设置 (Ctrl+,) - 配置OCR引擎和参数")

# 新代碼:
settings_btn.setToolTip(_('nav_settings_tooltip'))
```

```python
# 原代碼 (~261 行):
help_btn.setToolTip("帮助文档 - 查看使用说明")

# 新代碼:
help_btn.setToolTip(_('nav_help_tooltip'))
```

### 6. 設置對話框

**文件**: `ui/dialogs/settings_dialog.py`

```python
# 導入
from ui.strings import get_string as _

# 在 _init_ui 方法中 (~127 行)
# 原代碼:
self.tabs.addTab(ocr_tab, "🔍 OCR 引擎")

# 新代碼:
self.tabs.addTab(ocr_tab, _('tab_ocr_engine'))
```

```python
# 原代碼 (~130 行):
self.tabs.addTab(matching_tab, "🎯 匹配参数")

# 新代碼:
self.tabs.addTab(matching_tab, _('tab_matching'))
```

```python
# 原代碼 (~133 行):
self.tabs.addTab(performance_tab, "⚡ 性能优化")

# 新代碼:
self.tabs.addTab(performance_tab, _('tab_performance'))
```

```python
# 原代碼 (~136 行):
self.tabs.addTab(export_tab, "📤 导出设置")

# 新代碼:
self.tabs.addTab(export_tab, _('tab_export'))
```

```python
# 在 _create_ocr_tab 方法中 (~82 行)
# 原代碼:
ocr_group = QGroupBox("OCR识别引擎")

# 新代碼:
ocr_group = QGroupBox(_('ocr_group_title'))
```

```python
# 原代碼 (~85 行):
self.paddle_radio = QRadioButton("PaddleOCR（推荐，离线运行）")

# 新代碼:
self.paddle_radio = QRadioButton(_('ocr_paddle_label'))
```

```python
# 原代碼 (~88 行):
paddle_desc = QLabel("  无需网络，首次运行自动下载模型（约800MB）")

# 新代碼:
paddle_desc = QLabel(_('ocr_paddle_desc'))
```

```python
# 原代碼 (~94 行):
self.gemini_radio = QRadioButton("Gemini API（高级，需联网）")

# 新代碼:
self.gemini_radio = QRadioButton(_('ocr_gemini_label'))
```

```python
# 原代碼 (~97 行):
gemini_desc = QLabel("  古籍识别效果更好，需要Google API密钥")

# 新代碼:
gemini_desc = QLabel(_('ocr_gemini_desc'))
```

---

## 🔄 完整遷移步驟

### 步驟 1: 添加導入

在每個需要修改的文件頂部添加:

```python
from ui.strings import get_string as _
```

### 步驟 2: 逐行替換

按照上面的對照表，逐行替換硬編碼字符串

### 步驟 3: 測試

運行應用，檢查所有文字是否正常顯示

```bash
python3 main.py
```

### 步驟 4: 清理

如果發現 strings.py 中缺少某些 key，及時添加

---

## 📝 注意事項

1. **保持 key 命名規範** - 參考 `STRINGS_GUIDE.md`
2. **中英文同時提供** - 確保兩種語言都有定義
3. **變量名一致** - `{count}` 不能寫成 `{num}`
4. **保留原始字符串作為備份** - 方便對照

---

## ✅ 檢查清單

遷移完成後，檢查以下項目:

- [ ] 主窗口標題顯示正常
- [ ] 兩個上傳卡片標題正確
- [ ] 按鈕文字正確
- [ ] Toast 通知文字正確
- [ ] 設置對話框所有標籤正確
- [ ] 導航欄提示正確
- [ ] 切換語言後文字正確切換

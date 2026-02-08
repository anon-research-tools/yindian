# 引典 v2.0 - 界面文字管理指南

## 📁 文件位置

- **字符串定义**: `ui/strings.py`
- **使用示例**: `ui/strings_usage_example.py`

---

## 🚀 快速开始

### 1. 导入字符串管理器

```python
from ui.strings import get_string, get_string as _, set_locale
```

### 2. 使用字符串

```python
# 方式 1: 使用完整函数名
title = get_string('main_title')  # "引文智能匹配系统"

# 方式 2: 使用简写 _ (推荐)
subtitle = _('main_subtitle')  # "Ancient Text Citation Analysis Platform"

# 方式 3: 带变量的字符串
status = _('status_completed', count=42)  # "✓ 处理完成！发现 42 个匹配"
```

---

## 📝 修改界面文字

### 方法: 编辑 `ui/strings.py`

所有界面文字都定义在 `STRINGS` 字典中，格式如下:

```python
STRINGS = {
    'key_name': {
        'zh': '中文文字',
        'en': 'English Text',
    },
    # ... 更多定义
}
```

### 示例: 修改主标题

```python
# 找到这一行（约第 60 行）
'main_title': {
    'zh': '引文智能匹配系统',      # ← 修改这里
    'en': 'Intelligent Citation Matching System',  # ← 或这里
},
```

### 示例: 修改按钮文字

```python
# 找到这一行（约第 128 行）
'btn_start_matching': {
    'zh': '开始智能匹配',          # ← 修改这里
    'en': 'Start Matching',
},
```

---

## 🔍 查找文字 Key

### 方法 1: 使用搜索功能

```python
from ui.strings import search_keys

# 搜索包含 "error" 的所有 key
keys = search_keys('error')
print(keys)
# ['api_test_failed', 'dialog_report_not_found_title', 'error_api_key_required', ...]
```

### 方法 2: 列出所有 Key

```python
from ui.strings import list_all_keys

# 获取所有 key 的排序列表
all_keys = list_all_keys()
for key in all_keys:
    print(key)
```

### 方法 3: 终端搜索

```bash
cd "/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software"

# 在 strings.py 中搜索
grep -n "原典文献" ui/strings.py

# 或者搜索 key
grep -n "source_card" ui/strings.py
```

---

## 🌍 切换语言

### 临时切换

```python
from ui.strings import set_locale, _

# 切换到英文
set_locale('en')
print(_('main_title'))  # "Intelligent Citation Matching System"

# 切回中文
set_locale('zh')
print(_('main_title'))  # "引文智能匹配系统"
```

### 修改默认语言

编辑 `ui/strings.py` 第 19 行:

```python
DEFAULT_LOCALE = 'en'  # 改为英文
```

---

## ➕ 添加新文字

### 步骤

1. 在 `STRINGS` 字典中添加新的 key
2. 提供中文和英文两种版本
3. 在代码中使用新的 key

### 示例

```python
# 在 ui/strings.py 中添加
STRINGS = {
    # ... 现有定义 ...
    
    # 添加新的文字
    'my_new_button': {
        'zh': '我的新按钮',
        'en': 'My New Button',
    },
    'my_new_message': {
        'zh': '处理完成，共 {count} 个项目',
        'en': 'Completed, {count} items total',
    },
}
```

然后在代码中使用:

```python
from ui.strings import _

# 简单文字
button = QPushButton(_('my_new_button'))

# 带变量的文字
msg = _('my_new_message', count=10)  # "处理完成，共 10 个项目"
```

---

## 🗂️ Key 命名规范

为了保持代码整洁，请遵循以下命名规范:

| 前缀 | 含义 | 示例 |
|-----|------|------|
| `app_` | 应用级别 | `app_name`, `app_title` |
| `main_` | 主窗口 | `main_title`, `main_subtitle` |
| `source_card_` | 原典卡片 | `source_card_title_cn` |
| `target_card_` | 古籍库卡片 | `target_card_subtitle` |
| `btn_` | 按钮 | `btn_start_matching` |
| `nav_` | 导航 | `nav_home`, `nav_history` |
| `tab_` | 标签页 | `tab_ocr_engine` |
| `status_` | 状态提示 | `status_ready`, `status_completed` |
| `toast_` | Toast 通知 | `toast_success`, `toast_error` |
| `dialog_` | 对话框 | `dialog_confirm_title` |
| `ocr_` | OCR 相关 | `ocr_paddle_label` |
| `threshold_` | 阈值相关 | `threshold_high_label` |
| `export_` | 导出相关 | `export_format_label` |
| `history_` | 历史页面 | `history_title` |
| `error_` | 错误提示 | `error_api_key_required` |

---

## 📋 常用 Key 速查表

### 主窗口

| Key | 中文 | 英文 |
|-----|------|------|
| `main_title` | 引文智能匹配系统 | Intelligent Citation Matching System |
| `main_subtitle` | Ancient Text... | Ancient Text... |
| `btn_start_matching` | 开始智能匹配 | Start Matching |
| `btn_stop_processing` | 停止处理 | Stop Processing |
| `status_ready` | 支持批量上传... | Batch upload... |
| `copyright` | 引典 - 数字文献学... | YinDian - Digital... |

### 上传卡片

| Key | 说明 |
|-----|------|
| `source_card_title_cn` | 原典文献 |
| `source_card_subtitle` | Original Ancient Texts • 原书 |
| `target_card_title_cn` | 古籍典藏 |
| `target_card_subtitle` | Classical Text Collection • 文库 |
| `drop_hint_main` | 拖放PDF到这里 |
| `drop_hint_sub` | 或点击选择文件 |

### 设置对话框

| Key | 说明 |
|-----|------|
| `tab_ocr_engine` | 🔍 OCR 引擎 |
| `tab_matching` | 🎯 匹配参数 |
| `tab_performance` | ⚡ 性能优化 |
| `tab_export` | 📤 导出设置 |
| `ocr_paddle_label` | PaddleOCR（推荐...） |
| `ocr_gemini_label` | Gemini API（高级...） |

---

## 💡 高级用法

### 动态语言切换

```python
from ui.strings import set_locale, _

class SettingsDialog:
    def on_language_changed(self, index):
        languages = ['zh', 'en']
        set_locale(languages[index])
        self.update_ui_text()  # 刷新界面文字
```

### 带复数形式的文字

```python
# 定义
'file_count_label': {
    'zh': '{count} 个文件',  # 中文不需要复数变化
    'en': '{count} FILE(S)',  # 英文可能需要
}

# 使用
count = 1
label = _('file_count_label', count=count)  # "1 个文件"
```

---

## ⚠️ 注意事项

1. **不要删除现有的 key** - 可能导致程序报错
2. **添加新 key 时，尽量同时提供中英文**
3. **变量名用 {name} 格式** - 例如: `{count}`, `{name}`
4. **修改后重启应用生效**

---

## 🔧 故障排除

### Key 找不到

```python
# 如果返回 key 本身而不是文字，说明 key 不存在
text = _('non_existent_key')
print(text)  # "non_existent_key"
```

解决方法: 检查拼写，或在 `ui/strings.py` 中添加该 key

### 变量替换失败

```python
# 如果变量不匹配，会返回原始字符串
text = _('status_completed')  # 忘记传 count
print(text)  # 可能显示 "✓ 处理完成！发现 {count} 个匹配"
```

解决方法: 确保传入所有必需的变量

---

## 📊 统计信息

当前字符串库包含:
- **147** 个文字定义
- 支持 **2** 种语言 (中文/英文)
- 覆盖 **12** 个功能模块

---

如需更多帮助，请查看:
- 使用示例: `ui/strings_usage_example.py`
- 字符串定义: `ui/strings.py`

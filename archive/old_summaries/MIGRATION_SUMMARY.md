# 引典 v2.0 - 界面文字遷移完成總結

## ✅ 已完成的遷移

### 1. 主窗口 (`ui/main_window_v2.py`)
| 原硬編碼文字 | 現在使用的 Key |
|------------|---------------|
| 引典 - 古籍引文自动匹配系统 v2 | `app_full_name` |
| 引文智能匹配系统 | `main_title` |
| Ancient Text Citation Analysis Platform | `main_subtitle` |
| 开始智能匹配 | `btn_start_matching` |
| 停止处理 | `btn_stop_processing` |
| 支持批量上传 · 自动 OCR 识别 · 智能引文匹配 | `status_ready` |
| 引典 - 数字文献学核心工具 · Developed by 李周渊 | `copyright` |

### 2. 上傳卡片 (`ui/components/upload_card.py`)
| 原硬編碼文字 | 現在使用的 Key |
|------------|---------------|
| 拖放PDF到这里 | `drop_hint_main` |
| 或点击选择文件 | `drop_hint_sub` |
| 已添加 {count} 个文件 | `files_added_count` |
| {count} FILE(S) | `file_count_label` |

**註**: 卡片標題通過構造函數傳入，從主窗口傳入對應的 key

### 3. 導航欄 (`ui/components/navigation_rail.py`)
| 原硬編碼文字 | 現在使用的 Key |
|------------|---------------|
| 主页 | `nav_home` |
| 历史 | `nav_history` |
| 设置 | `nav_settings` |
| 帮助 | `nav_help` |

### 4. 設置對話框 (`ui/dialogs/settings_dialog.py`)
| 原硬編碼文字 | 現在使用的 Key |
|------------|---------------|
| 设置 (窗口標題) | `nav_settings` |
| 🔍 OCR 引擎 | `tab_ocr_engine` |
| 🎯 匹配参数 | `tab_matching` |
| ⚡ 性能优化 | `tab_performance` |
| 📤 导出设置 | `tab_export` |
| OCR识别引擎 | `ocr_group_title` |
| PaddleOCR（推荐，离线运行） | `ocr_paddle_label` |
| 无需网络，首次运行自动下载模型（约800MB） | `ocr_paddle_desc` |
| Gemini API（高级，需联网） | `ocr_gemini_label` |
| 古籍识别效果更好，需要Google API密钥 | `ocr_gemini_desc` |
| API Key: | `api_key_label` |
| 匹配阈值 | `threshold_group_title` |
| 高置信度阈值: | `threshold_high_label` |
| 中置信度阈值: | `threshold_medium_label` |
| 低置信度阈值: | `threshold_low_label` |
| 阈值越高... | `threshold_hint` |
| OCR性能设置 | `performance_group_title` |
| OCR并行进程数: | `parallel_workers_label` |
| 图像预处理 | `preprocess_group_title` |
| 注意：预处理会增加OCR处理时间 | `preprocess_warning` |
| 外观设置 | `appearance_group_title` |
| 切换应用程序的颜色主题 | `dark_mode_desc` |
| 导出设置 | `export_group_title` |
| 默认导出格式: | `export_format_label` |
| 处理完成后将自动导出为选定格式的报告 | `export_format_desc` |
| 取消 | `cancel` |
| 保存 | `save` |

---

## 📝 如何使用

### 修改界面文字

打開 `ui/strings.py`，找到對應的 key，修改即可：

```python
'main_title': {
    'zh': '你的新標題',  # 修改這裡
    'en': 'Your New Title',  # 同時修改英文
},
```

### 添加新文字

在 `ui/strings.py` 的 `STRINGS` 字典中添加：

```python
'my_new_key': {
    'zh': '中文文字',
    'en': 'English Text',
},
```

### 切換語言

```python
from ui.strings import set_locale

set_locale('en')  # 切換到英文
set_locale('zh')  # 切換到中文
```

---

## 📁 文件清單

### 核心文件
- `ui/strings.py` - 所有界面文字定義 (147 個 key)

### 已遷移的文件
- `ui/main_window_v2.py` ✅
- `ui/components/upload_card.py` ✅
- `ui/components/navigation_rail.py` ✅
- `ui/dialogs/settings_dialog.py` ✅

### 文檔
- `docs/STRINGS_GUIDE.md` - 使用指南
- `docs/MIGRATION_TO_STRINGS.md` - 遷移指南
- `MIGRATION_SUMMARY.md` - 本文件

---

## 🔍 快速查找

需要修改特定文字？使用以下命令：

```bash
# 在 strings.py 中搜索
grep -n "要查找的文字" ui/strings.py

# 列出所有 key
python3 -c "from ui.strings import list_all_keys; print('\n'.join(list_all_keys()))"

# 搜索包含特定詞的 key
python3 -c "from ui.strings import search_keys; print(search_keys('error'))"
```

---

## ✅ 驗證測試

運行以下命令驗證所有遷移：

```bash
cd "/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software"

# 測試導入
python3 -c "from ui.main_window_v2 import MainWindow; print('✓ 主窗口 OK')"
python3 -c "from ui.components.upload_card import UploadCard; print('✓ 上傳卡片 OK')"
python3 -c "from ui.components.navigation_rail import NavigationRail; print('✓ 導航欄 OK')"
python3 -c "from ui.dialogs.settings_dialog import SettingsDialog; print('✓ 設置對話框 OK')"

# 測試字符串
python3 -c "from ui.strings import get_string as _; print(_('main_title'))"
```

---

## 🎉 完成！

現在，所有主要界面的文字都已經集中到 `ui/strings.py` 管理。

修改界面文字只需：
1. 打開 `ui/strings.py`
2. 找到對應的 key
3. 修改值
4. **重啟應用**即可看到效果

無需再修改其他代碼文件！

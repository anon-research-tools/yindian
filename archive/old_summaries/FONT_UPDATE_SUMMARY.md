# 字體更新總結

## 🎨 新字體方案：現代學術風格

已將界面字體全面升級為「方案 A：現代學術風格」。

---

## 📋 字體搭配

| 用途 | 字體 | 風格特點 |
|-----|------|---------|
| **中文標題** | 思源宋體 (Source Han Serif CN) | 學術出版首選，筆畫清晰有力度 |
| **中文正文** | 霞鹜文楷 (LXGW WenKai) | 文藝氣質，閱讀極其舒適 |
| **英文/數字** | Cactus Classical Serif | 古典襯線，優雅精緻 |
| **數據/代碼** | JetBrains Mono | 專業等寬字體，清晰易讀 |

---

## 📝 修改的文件

1. **ui/styles/fonts.py** - 完全重寫字體配置系統
   - 新增字體族配置（chinese-display, chinese-body, latin-display, data）
   - 新增字間距系統（LETTER_SPACING）
   - 新增行高系統（LINE_HEIGHT）
   - 優化字體樣式定義

2. **ui/styles/theme_manager.py** - 更新全局字體族
   - QWidget 默認字體改為霞鹜文楷優先

3. **ui/main_window_v2.py** - 使用新字體 API
   - 主標題使用 `fonts.font_display()`（思源宋體）
   - 副標題使用 `fonts.font_body_large()`（霞鹜文楷）
   - 狀態提示使用 `fonts.font_caption()`（霞鹜文楷）
   - 版權文字使用 `fonts.font_caption_small()`（霞鹜文楷）

4. **ui/components/upload_card.py** - 卡片字體優化
   - 英文標題使用 `fonts.font_english_label()`（Cactus Classical Serif）
   - 中文標題使用 `fonts.font_title_large()`（霞鹜文楷 Medium）
   - 拖放提示使用 `fonts.font_label()`（霞鹜文楷 Medium）
   - 文件計數使用 `fonts.font_data_small()`（JetBrains Mono）

---

## 📥 字體下載

請參見 `resources/fonts/README.md` 獲取詳細下載說明。

### 快速下載鏈接

1. **思源宋體**: https://github.com/adobe-fonts/source-han-serif/releases
   - 下載 `SourceHanSerifCN-Bold.otf`

2. **霞鹜文楷**: https://github.com/lxgw/LxgwWenKai/releases
   - 下載 `LXGWWenKai-Regular.ttf`

3. **Cactus Classical Serif**: https://fonts.google.com/specimen/Cactus+Classical+Serif
   - 下載 `CactusClassicalSerif-Regular.ttf`

4. **JetBrains Mono**: https://www.jetbrains.com/lp/mono/
   - 下載 `JetBrainsMono-Regular.ttf`

---

## 🔧 字體安裝方式

### 方式一：系統安裝（推薦）
將字體安裝到系統，所有應用都能使用。

**macOS:**
```bash
cp *.ttf *.otf ~/Library/Fonts/
```

**Windows:**
右鍵字體文件 → 安裝

### 方式二：項目目錄
將字體文件放入 `resources/fonts/` 目錄：
```
resources/fonts/
├── SourceHanSerifCN-Bold.otf
├── LXGWWenKai-Regular.ttf
├── CactusClassicalSerif-Regular.ttf
└── JetBrainsMono-Regular.ttf
```

---

## 🎯 字體效果預覽

### 主標題
```
引典·引文智能匹配系統
```
**字體**: 思源宋體 Bold  
**特點**: 學術出版氣質，莊重有力

### 卡片標題
```
原典文獻
```
**字體**: 霞鹜文楷 Medium  
**特點**: 溫潤優雅，有文化氣息

### 正文提示
```
拖放PDF到這裡，或點擊選擇文件
```
**字體**: 霞鹜文楷 Regular  
**特點**: 閱讀舒適，長時間不疲勞

### 英文標籤
```
SOURCE DOCUMENTS
```
**字體**: Cactus Classical Serif  
**特點**: 古典襯線，精緻優雅

### 數據顯示
```
12
```
**字體**: JetBrains Mono  
**特點**: 等寬清晰，專業感強

---

## ⚠️ 未安裝字體時的備選

如果沒有安裝上述字體，程序會自動使用系統備選：

| 目標字體 | 系統備選 |
|---------|---------|
| 思源宋體 | Noto Serif CJK SC → Songti SC → SimSun |
| 霞鹜文楷 | PingFang SC → Microsoft YaHei |
| Cactus Classical | Georgia → Times New Roman |
| JetBrains Mono | Monaco → Consolas |

---

## ✅ 驗證結果

```bash
python3 -m py_compile ui/styles/fonts.py ui/styles/theme_manager.py \
    ui/components/upload_card.py ui/main_window_v2.py
# ✓ 所有文件語法檢查通過！
```

---

## 🚀 下一步

1. **下載並安裝字體**（見上方鏈接）
2. **重新啟動應用**查看效果
3. 如需調整，修改 `ui/styles/fonts.py` 中的配置

---

*更新時間: 2026-02-06*

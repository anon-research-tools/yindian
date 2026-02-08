# UI 排版優化總結

本次優化主要針對界面設計中的**行間距、字間距、字體**等排版細節進行美化，讓整體視覺更加精緻、專業。

---

## 📝 優化內容總覽

### 1. 字體系統優化 (`ui/styles/fonts.py`)

#### 新增排版系統
- **字間距系統 (LETTER_SPACING)**:
  - `tight`: -0.02em - 用於大標題
  - `normal`: 0 - 標準
  - `wide`: 0.02em - 用於小標題
  - `wider`: 0.04em - 用於英文標籤
  - `widest`: 0.08em - 用於裝飾性文字

- **行高系統 (LINE_HEIGHT)**:
  - `tight`: 1.25 - 標題用
  - `snug`: 1.375 - 小標題
  - `normal`: 1.5 - 正文
  - `relaxed`: 1.625 - 長文本

#### 字體樣式升級
- 為每個字體樣式添加了 `spacing` 和 `line_height` 屬性
- 優化了中文字體顯示，優先使用系統字體（PingFang SC, Microsoft YaHei）
- 調整了 Display/Headline/Title 層級的字重，讓層次更分明

### 2. 主題樣式優化 (`ui/styles/theme_manager.py`)

#### 全局樣式改進
- 字體族優先使用中文系統字體: `"PingFang SC", "Microsoft YaHei", "Hiragino Sans GB"`
- 新增樣式類:
  - `#headerTitle`: 主標題樣式，字間距 0.03em，行高 1.3
  - `#sectionTitle`: 區塊標題樣式
  - `#cardTitle`: 卡片標題樣式，字間距 0.04em
  - `#englishLabel`: 英文標籤樣式，大寫，字間距 0.08em

- 按鈕樣式優化:
  - 增加字間距 0.02em
  - 最小高度提升到 36px
  - Primary 按鈕字重 600，字間距 0.03em

### 3. 上傳卡片美化 (`ui/components/upload_card.py`)

#### 佈局優化
- 區塊間距從 16px 增加到 20px
- 頂部標題區域間距從 4px 增加到 6px
- 拖放區域內部間距從 12px 增加到 16px

#### 字體優化
- **卡片標題**: 
  - 字體大小 18px
  - 字重 DemiBold (更適合中文)
  - 字間距 1.2px
  
- **英文標籤**: 
  - 自動轉大寫
  - 字間距 0.8px
  - 使用 IBM Plex Mono 字體

- **拖放提示文字**:
  - 主提示: 14px，Medium 字重，字間距 0.04em
  - 次提示: 12px，字間距 0.5px

- **圖標**: 從 32px 提升到 40px，增加底部邊距

- **頁腳**: 字體大小 10px，增加頂部間距

### 4. 導航欄優化 (`ui/components/navigation_rail.py`)

- Logo 尺寸從 36px 提升到 40px
- Logo 字體: 20px，字重 700，字間距 2px
- 導航按鈕間距從 8px 增加到 12px
- Logo 與導航間距從 48px 調整為 40px

### 5. 主窗口佈局優化 (`ui/main_window_v2.py`)

#### 標題區域
- 內邊距: 48, 32, 48, 24 (增加垂直空間)
- 標題與副標題間距: 8px
- **主標題**:
  - 字體: 28px，Bold
  - 字間距: 3px (0.06em)
  - 使用系統中文字體

- **副標題**:
  - 字體: 14px
  - 字間距: 0.8px
  - 顏色使用 text-muted

#### 內容區域
- 內邊距: 64, 24, 64, 24
- 元素間距: 32px
- 卡片間距: 48px

#### 按鈕區域
- 按鈕間距: 20px
- **開始按鈕**:
  - 字體: 15px，字重 600
  - 字間距: 0.08em (非常寬鬆，突出重要)
  - 圓角: 8px
  - 內邊距: 0 56px
  - 最小高度: 48px

- **停止按鈕**:
  - 字間距: 0.06em
  - 與開始按鈕保持一致的高度和圓角

#### 狀態提示
- 字體: 12px
- 字間距: 0.5px
- 頂部邊距: 8px

#### 底部版權
- 內邊距: 48, 20, 48, 20
- 字體: 11px
- 字間距: 0.4px

### 6. 響應式配置優化 (`ui/styles/responsive.py`)

- **卡片內邊距**:
  - xs: 16px (原 12px)
  - sm: 20px (原 16px)
  - md: 28px (原 24px)
  - lg: 32px (原 28px)
  - xl: 36px (原 32px)
  - 2xl: 40px (原 36px)

- **拖放區域高度**:
  - xs: 180px (原 160px)
  - sm: 200px (原 180px)
  - md: 220px (原 200px)
  - lg: 240px (原 220px)
  - xl: 260px (原 240px)
  - 2xl: 280px (原 260px)

---

## 🎨 設計原則

### 字間距原則
1. **大標題**使用較緊的字間距 (-0.02em ~ 0)，保持整體感
2. **中等標題**使用適中字間距 (0.02em ~ 0.04em)，增加可讀性
3. **小標籤/英文**使用較寬字間距 (0.04em ~ 0.08em)，突出精緻感
4. **正文**保持默認或輕微加寬 (0 ~ 0.02em)，確保閱讀舒適

### 行高原則
1. **標題**: 1.25 ~ 1.3，緊湊有力
2. **小標題**: 1.375 ~ 1.4，稍寬鬆
3. **正文**: 1.5 ~ 1.6，舒適閱讀

### 字重原則 (中文)
1. **大標題**: Bold (700) 或 DemiBold
2. **小標題**: SemiBold (600) 或 Medium (500)
3. **正文**: Regular (400) 或 Medium (500)
4. **提示文字**: Regular (400)

---

## ✅ 驗證結果

所有修改文件已通過 Python 語法檢查，無錯誤。

```bash
python3 -m py_compile ui/styles/fonts.py ui/styles/theme_manager.py \
    ui/components/upload_card.py ui/components/navigation_rail.py \
    ui/main_window_v2.py ui/styles/responsive.py
# 所有文件語法檢查通過！
```

---

## 🚀 使用建議

1. **重新啟動應用**以查看所有排版優化效果
2. 在不同分辨率下測試，確保響應式佈局正常
3. 如有需要，可以在 `ui/styles/fonts.py` 中進一步調整 LETTER_SPACING 值

---

*優化完成時間: 2026-02-06*

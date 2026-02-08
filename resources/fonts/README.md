# 字體安裝說明

## 方案 A：現代學術風格字體

為了獲得最佳的視覺體驗，請下載並安裝以下字體：

### 1. 思源宋體 (Source Han Serif CN) - 中文標題
**用途**: 頁面主標題、區塊標題

- **下載**: https://github.com/adobe-fonts/source-han-serif/releases
- **需要的文件**: `SourceHanSerifCN-Bold.otf` (或全家族)
- **備選**: 系統會自動使用 Noto Serif CJK SC、Songti SC 等系統字體

### 2. 霞鹜文楷 (LXGW WenKai) - 中文正文
**用途**: 正文、標籤、按鈕文字

- **下載**: https://github.com/lxgw/LxgwWenKai/releases
- **需要的文件**: `LXGWWenKai-Regular.ttf`
- **推薦**: 這是開源字體，強烈建議安裝以獲得最佳閱讀體驗

### 3. Cactus Classical Serif - 英文/數字展示
**用途**: 英文標籤、裝飾性文字

- **下載**: https://fonts.google.com/specimen/Cactus+Classical+Serif
- **需要的文件**: `CactusClassicalSerif-Regular.ttf`
- **備選**: 系統會自動使用 Georgia、Times New Roman 等系統字體

### 4. JetBrains Mono - 代碼/數據
**用途**: 文件計數、數據顯示

- **下載**: https://www.jetbrains.com/lp/mono/
- **需要的文件**: `JetBrainsMono-Regular.ttf`
- **備選**: 系統會自動使用 Monaco、Consolas 等系統等寬字體

---

## 快速安裝步驟

### macOS

1. 下載上述字體文件
2. 雙擊字體文件，點擊「安裝字體」
3. 或在終端運行：
   ```bash
   # 複製到系統字體目錄
   cp *.ttf *.otf ~/Library/Fonts/
   ```

### Windows

1. 下載上述字體文件
2. 右鍵點擊字體文件，選擇「安裝」
3. 或將字體文件複製到 `C:\Windows\Fonts\`

### Linux

```bash
# 複製到用戶字體目錄
mkdir -p ~/.local/share/fonts
cp *.ttf *.otf ~/.local/share/fonts/
fc-cache -fv
```

---

## 項目字體目錄（可選）

您也可以將字體文件放在本目錄 (`resources/fonts/`) 下，
程序會自動加載：

```
resources/fonts/
├── SourceHanSerifCN-Bold.otf
├── LXGWWenKai-Regular.ttf
├── CactusClassicalSerif-Regular.ttf
└── JetBrainsMono-Regular.ttf
```

---

## 字體預覽

### 思源宋體 - 學術出版首選
> 引典·引文智能匹配系統

特點：筆畫清晰有力，適合標題展示

### 霞鹜文楷 - 文藝氣質
> 拖放PDF到這裡，或點擊選擇文件

特點：楷書筆意，閱讀極其舒適

### Cactus Classical Serif - 古典優雅
> SOURCE DOCUMENTS

特點：古典襯線，與宋體完美搭配

### JetBrains Mono - 專業等寬
> 12 files added

特點：專為代碼設計，清晰易讀

---

## 沒有安裝字體？

如果沒有安裝上述字體，程序會自動使用系統備選字體：

- **中文**: PingFang SC / Microsoft YaHei / Hiragino Sans GB
- **英文**: Georgia / Times New Roman
- **等寬**: Monaco / Consolas

雖然效果會略有不同，但整體風格仍然保持一致。

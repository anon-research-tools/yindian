# 引典 v2.0 - 启动指南 🚀

## 🎯 快速启动（3 种方式）

### 方式 1：双击启动（最简单）✨

在 Finder 中找到以下文件之一，双击即可启动：

1. **引典v2.app** （推荐）
   - 位置：`software/引典v2.app`
   - 像普通 macOS 应用一样使用
   - 可以拖到"应用程序"文件夹或 Dock

2. **启动引典v2.command**
   - 位置：`software/启动引典v2.command`
   - 会打开终端窗口显示启动信息

### 方式 2：终端启动

```bash
cd "/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software"
export YINDIAN_UI_VERSION=v2
python3 main.py
```

### 方式 3：测试模式（仅界面）

```bash
cd "/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software"
python3 test_v2_ui.py
```

---

## ⚠️ 首次启动提示

### macOS 安全提示
首次双击 `.command` 或 `.app` 文件时，macOS 可能会提示"无法打开"：

**解决方法**：
1. 右键点击文件
2. 选择"打开"
3. 在弹出对话框中点击"打开"
4. 下次就可以直接双击了

或者在终端运行：
```bash
xattr -cr "/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software/引典v2.app"
xattr -cr "/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software/启动引典v2.command"
```

---

## ✅ 启动后你会看到

1. **窗口尺寸**：1440×900
2. **左侧导航栏**：黑色，64px 宽
   - Logo "引"（红底白字）
   - Home / Projects / History / Settings 图标
3. **主界面**：
   - 标题 "引文智能匹配系统"
   - 两个上传卡片（原典文献 + 古籍典藏）
   - 横幅消息
   - "开始智能匹配" 按钮

---

## 🔧 常见问题

### 问题 1：提示 "No module named 'PyQt6'"

**解决**：
```bash
python3 -m pip install PyQt6 --break-system-packages
```

### 问题 2：窗口不显示或闪退

**检查**：
```bash
cd "/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software"
python3 -c "from ui.main_window_v2 import MainWindow; print('✓ 导入成功')"
```

### 问题 3：字体显示为中文字体

这是正常的！Sora 和 IBM Plex Mono 需要单独下载：
- **Sora**: https://fonts.google.com/specimen/Sora
- **IBM Plex Mono**: https://fonts.google.com/specimen/IBM+Plex+Mono

放置位置：
- `resources/fonts/Sora-VariableFont_wght.ttf`
- `resources/fonts/IBMPlexMono-Regular.ttf`

程序会自动使用系统中文字体作为后备，功能完全正常。

---

## 📍 文件位置

```
software/
├── 引典v2.app                    ← 双击启动（推荐）
├── 启动引典v2.command             ← 双击启动（备用）
├── main.py                       ← 主程序
├── test_v2_ui.py                 ← 测试界面
└── 如何启动.md                    ← 本文档
```

---

## 🎉 享受使用！

启动成功后，你可以：
1. 上传 PDF 文件（拖放或点击）
2. 点击左侧导航切换页面
3. 管理项目和查看历史
4. 开始智能匹配处理

有问题查看：
- **用户指南**：`USER_GUIDE_V2.md`
- **项目完成报告**：`PROJECT_COMPLETE.md`
- **设计系统**：`DESIGN_SYSTEM_V2.md`

---

**版本**：v2.0.0
**更新**：2026-02-05
**风格**：Japanese-Swiss Design

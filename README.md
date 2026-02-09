# 引典 (YinDian) - 古籍引文智能匹配系统

[![Release](https://img.shields.io/github/v/release/anon-research-tools/yindian)](https://github.com/anon-research-tools/yindian/releases)
[![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Windows%20%7C%20Linux-blue)](https://github.com/anon-research-tools/yindian/releases)
[![Python](https://img.shields.io/badge/python-3.9+-green)](https://www.python.org/)

**引典**是一个专为古籍文献研究设计的智能引文匹配系统。它能够自动识别古籍 PDF 中的文本，并在大规模语料库中追踪引文来源，帮助研究者快速定位文献出处。

---

<h2 align="center">📥 立即下载</h2>

<p align="center">
  <b>选择您的操作系统，下载后解压即可使用</b>
</p>

<table align="center">
  <tr>
    <td align="center" width="200">
      <h3>🍎 macOS</h3>
      <a href="https://github.com/anon-research-tools/yindian/releases/latest/download/yindian_v2.0.0_macOS.zip">
        <img src="https://img.shields.io/badge/下载-macOS-black?style=for-the-badge&logo=apple" alt="Download for macOS"/>
      </a>
      <br/><br/>
      <sub>解压后双击<br/><code>启动引典.command</code></sub>
    </td>
    <td align="center" width="200">
      <h3>🪟 Windows</h3>
      <a href="https://github.com/anon-research-tools/yindian/releases/latest/download/yindian_v2.0.0_Windows.zip">
        <img src="https://img.shields.io/badge/下载-Windows-blue?style=for-the-badge&logo=windows" alt="Download for Windows"/>
      </a>
      <br/><br/>
      <sub>解压后双击<br/><code>启动引典.bat</code></sub>
    </td>
    <td align="center" width="200">
      <h3>🐧 Linux</h3>
      <a href="https://github.com/anon-research-tools/yindian/releases/latest/download/yindian_v2.0.0_Linux.tar.gz">
        <img src="https://img.shields.io/badge/下载-Linux-orange?style=for-the-badge&logo=linux" alt="Download for Linux"/>
      </a>
      <br/><br/>
      <sub>解压后运行<br/><code>./启动引典.sh</code></sub>
    </td>
  </tr>
</table>

<p align="center">
  <sub>⚠️ 首次运行需要联网安装依赖，请耐心等待 | 需要 Python 3.9+ 环境</sub>
  <br/>
  <sub>🍎 <b>macOS</b>：双击 <code>启动引典.command</code> 即可运行 | 🪟 <b>Windows</b>：如遇安全提示，点击「更多信息」→「仍要运行」</sub>
</p>

<p align="center">
  <a href="https://github.com/anon-research-tools/yindian/releases">📋 查看所有版本</a>
</p>

---

## 目录

- [核心功能](#核心功能)
- [下载安装](#下载安装)
- [使用指南](#使用指南)
- [工作原理](#工作原理)
- [注意事项](#注意事项)
- [技术规格](#技术规格)
- [常见问题](#常见问题)
- [开发者文档](#开发者文档)

---

## 核心功能

### 1. PDF 文档处理
- 支持批量上传 PDF 文档
- 自动提取页面图像（使用 PyMuPDF）
- 智能分页处理，支持大型文档

### 2. 双引擎 OCR 识别
| 引擎 | 特点 | 适用场景 |
|------|------|----------|
| **PaddleOCR** | 本地运行、免费、速度快 | 常规古籍、批量处理 |
| **Gemini** | 云端 AI、精度高、需 API Key | 复杂版面、手写体 |

- 自动图像预处理（降噪、二值化、纠偏）
- 并行 OCR 处理，充分利用多核 CPU
- 智能缓存，避免重复识别

### 3. 智能引文匹配
采用三重匹配策略，确保高召回率：

| 策略 | 原理 | 优势 |
|------|------|------|
| **滑动窗口** | 逐字符滑动比对 | 精确匹配短引文 |
| **SimHash** | 文本指纹相似度 | 快速筛选候选 |
| **Whoosh** | 全文检索索引 | 模糊匹配、容错 |

- 支持繁简体自动转换
- 异体字规范化处理
- 可调节匹配阈值

### 4. 多格式报告导出
- **HTML**: 交互式网页报告，支持高亮显示
- **Excel**: 结构化数据，便于统计分析
- **Word**: 学术论文格式，可直接引用
- **PDF**: 正式报告格式

---

## 下载安装

### 方式一：下载分发包（推荐）

从 [Release 页面](https://github.com/anon-research-tools/yindian/releases) 下载对应平台的分发包：

| 平台 | 下载文件 | 安装方式 |
|------|----------|----------|
| **macOS** | `yindian_v2.0.0_macOS.zip` | 解压后双击 `启动引典.command` |
| **Windows** | `yindian_v2.0.0_Windows.zip` | 解压后双击 `启动引典.bat` |
| **Linux** | `yindian_v2.0.0_Linux.tar.gz` | 解压后运行 `./启动引典.sh` |

> 首次运行会自动安装 Python 依赖，需要联网，请耐心等待。

<details>
<summary><b>🍎 macOS 安全提示（点击展开）</b></summary>

由于应用未经 Apple 签名，首次打开时 macOS 可能会阻止运行。解决方法：

**方法一（最简单）**：双击 `启动引典.command` 脚本，它会自动处理权限问题并启动应用

**方法二**：右键点击 `引典.app` → 选择「打开」→ 在弹出的对话框中点击「打开」

**方法三**：打开终端，运行以下命令移除隔离属性：
```bash
xattr -cr ~/Downloads/引典_macOS/引典.app
```

</details>

<details>
<summary><b>🪟 Windows 安全提示（点击展开）</b></summary>

首次运行时，Windows SmartScreen 可能显示「Windows 已保护你的电脑」警告。解决方法：

1. 点击「更多信息」
2. 点击「仍要运行」

如果防火墙询问网络访问权限，请点击「允许访问」以便下载依赖。

</details>

### 方式二：从源码运行

```bash
# 1. 克隆项目
git clone https://github.com/anon-research-tools/yindian.git
cd yindian

# 2. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 启动应用
python main.py
```

### 系统要求

- **操作系统**: macOS 10.15+ / Windows 10+ / Ubuntu 20.04+
- **Python**: 3.9 或更高版本
- **内存**: 4GB+ RAM（处理大型文档建议 8GB+）
- **磁盘**: 2GB+ 可用空间（含 OCR 模型）

---

## 使用指南

### 基本工作流程

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  上传 PDF   │ →  │  OCR 识别   │ →  │  建立索引   │ →  │  匹配引文   │
│  (原书+古籍) │    │  (提取文本)  │    │  (SimHash)  │    │  (生成报告)  │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
```

### 详细步骤

#### 1. 创建项目
启动应用后，点击「新建项目」，输入项目名称。

#### 2. 上传文档
- **原书 (Source)**: 需要查找引文来源的文档（如某学者的著作）
- **古籍库 (Target)**: 可能被引用的语料库（如四库全书、古籍丛书）

将 PDF 文件拖拽到对应的上传区域。

#### 3. 开始处理
点击「开始匹配」按钮，系统将自动执行：
1. **提取**: PDF 页面转换为图像
2. **OCR**: 图像文字识别
3. **索引**: 建立文本检索索引
4. **匹配**: 执行引文匹配算法

#### 4. 查看结果
处理完成后，可在结果页面查看匹配结果：
- 原文段落与匹配古籍的对照
- 匹配相似度评分
- 古籍来源定位（册/页/行）

#### 5. 导出报告
选择需要的格式导出报告，用于学术研究或进一步分析。

---

## 工作原理

### 处理流程详解

```
PDF 文档
    │
    ▼
┌───────────────────────────────────────┐
│  1. PDF 提取 (PyMuPDF)                │
│     - 每页转为 300 DPI 图像            │
│     - 自动检测页面方向                 │
└───────────────────────────────────────┘
    │
    ▼
┌───────────────────────────────────────┐
│  2. 图像预处理                         │
│     - 降噪 (OpenCV)                   │
│     - 二值化 (自适应阈值)              │
│     - 纠偏 (霍夫变换)                  │
│     - 缩放至 OCR 最佳尺寸              │
└───────────────────────────────────────┘
    │
    ▼
┌───────────────────────────────────────┐
│  3. OCR 识别                          │
│     - PaddleOCR: 本地深度学习模型      │
│     - Gemini: 云端多模态 AI           │
│     - 并行处理 + 结果缓存              │
└───────────────────────────────────────┘
    │
    ▼
┌───────────────────────────────────────┐
│  4. 文本规范化                         │
│     - 繁简体转换                       │
│     - 异体字统一                       │
│     - 标点符号规范化                   │
└───────────────────────────────────────┘
    │
    ▼
┌───────────────────────────────────────┐
│  5. 索引构建                          │
│     - Whoosh 全文索引                 │
│     - SimHash 指纹库                  │
└───────────────────────────────────────┘
    │
    ▼
┌───────────────────────────────────────┐
│  6. 引文匹配                          │
│     - 滑动窗口精确匹配                 │
│     - SimHash 快速筛选                │
│     - Whoosh 模糊检索                 │
│     - 综合评分排序                     │
└───────────────────────────────────────┘
    │
    ▼
匹配结果报告
```

### 匹配算法说明

**滑动窗口匹配**
- 将原文按固定窗口大小切分
- 在目标语料中逐位置比对
- 计算字符级别的匹配率

**SimHash 相似度**
- 将文本转换为 64 位指纹
- 通过汉明距离计算相似度
- 适合快速筛选大规模语料

**Whoosh 全文检索**
- 基于 BM25 算法的相关性排序
- 支持分词和模糊匹配
- 容忍 OCR 识别错误

---

## 注意事项

### OCR 相关

1. **图像质量影响识别率**
   - 扫描件建议 300 DPI 以上
   - 避免严重倾斜或模糊的图像
   - 水印、印章可能干扰识别

2. **PaddleOCR 图像尺寸限制**
   - 单边最大 4000 像素
   - 系统会自动缩放超大图像
   - 缩放可能略微影响识别精度

3. **Gemini OCR 需要 API Key**
   - 在设置中配置 Google API Key
   - 每月有免费额度限制
   - 网络问题可能导致超时

### 匹配相关

4. **匹配阈值调节**
   - 阈值过高：可能漏掉有效匹配
   - 阈值过低：可能产生误匹配
   - 建议从 0.6 开始调整

5. **古籍版本差异**
   - 不同版本的古籍文字可能有差异
   - 抄本、刻本的异文需要人工复核
   - 系统提供参考，最终判断需人工

6. **处理时间估算**
   - OCR: 约 2-3 秒/页
   - 匹配: 取决于语料库大小
   - 建议先用小样本测试

### 数据安全

7. **本地处理优先**
   - PaddleOCR 完全本地运行
   - 项目数据存储在本地 SQLite
   - 仅 Gemini OCR 需要联网

8. **备份建议**
   - 重要项目请定期备份
   - 项目文件位于用户目录下
   - 导出报告作为额外备份

---

## 技术规格

### 核心依赖

| 组件 | 版本 | 用途 |
|------|------|------|
| Python | 3.9+ | 运行环境 |
| PyQt6 | 6.5+ | 图形界面 |
| PaddleOCR | 2.7+ | 本地 OCR |
| PaddlePaddle | 2.5+ | 深度学习框架 |
| Whoosh | 2.7+ | 全文检索 |
| SimHash | 2.1+ | 文本指纹 |
| PyMuPDF | 1.23+ | PDF 处理 |
| OpenCV | 4.8+ | 图像处理 |

### 性能指标

| 指标 | 典型值 |
|------|--------|
| 启动时间 | 2-3 秒 |
| 内存占用 | 300-500 MB |
| OCR 速度 | 2-3 秒/页 |
| 匹配速度 | 100-500 ms/文档 |

---

## 常见问题

### Q: 启动时闪退或无反应？

**A**: 检查 Python 环境和依赖：
```bash
python3 -c "from PyQt6.QtWidgets import QApplication; print('PyQt6 OK')"
python3 -c "from paddleocr import PaddleOCR; print('PaddleOCR OK')"
```
如有报错，重新安装对应依赖。

### Q: OCR 识别率很低？

**A**: 可能原因：
1. 图像质量差 → 使用更高分辨率扫描件
2. 版面复杂 → 尝试切换到 Gemini 引擎
3. 字体特殊 → 启用图像预处理选项

### Q: 匹配结果为空？

**A**: 检查：
1. OCR 是否成功（查看 OCR 输出目录）
2. 索引是否建立（查看索引目录）
3. 匹配阈值是否过高（尝试降低到 0.5）

### Q: 处理速度很慢？

**A**: 优化建议：
1. 启用 OCR 缓存（默认开启）
2. 减少并行进程数（如内存不足）
3. 先处理小批量测试

### Q: 如何使用 Gemini OCR？

**A**:
1. 获取 Google API Key（[申请地址](https://makersuite.google.com/app/apikey)）
2. 在设置中填入 API Key
3. 切换 OCR 引擎为 Gemini

---

## 开发者文档

### 项目结构

```
yindian/
├── main.py                 # 应用入口
├── core/                   # 核心处理模块
│   ├── pipeline.py         # 处理流水线
│   ├── ocr_engine.py       # OCR 引擎封装
│   ├── parallel_ocr.py     # 并行 OCR
│   ├── matcher.py          # 匹配算法
│   ├── whoosh_index.py     # Whoosh 索引
│   └── simhash_index.py    # SimHash 索引
├── ui/                     # PyQt6 界面
│   ├── main_window.py      # 主窗口
│   ├── design/             # 设计系统
│   ├── views/              # 页面视图
│   ├── widgets/            # UI 组件
│   └── dialogs/            # 对话框
├── models/                 # 数据模型
├── export/                 # 报告导出
├── docs/                   # 详细文档
├── tests/                  # 测试套件
└── scripts/                # 构建脚本
```

### 相关文档

- [开发者指南](docs/DEVELOPER_GUIDE.md) - 代码架构详解
- [设计系统](docs/DESIGN_SYSTEM.md) - UI 设计规范
- [完整安装指南](docs/COMPLETE_SETUP_GUIDE.md) - 环境配置
- [更新日志](docs/CHANGELOG.md) - 版本历史

### 运行测试

```bash
# 单元测试
python -m pytest tests/

# 集成测试
python -m pytest tests/integration/

# 覆盖率报告
python -m pytest --cov=core tests/
```

---

## 许可证

本项目仅供学术研究和教育用途。

---

## 致谢

- [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) - 优秀的开源 OCR 引擎
- [PyQt6](https://www.riverbankcomputing.com/software/pyqt/) - 跨平台 GUI 框架
- [Whoosh](https://whoosh.readthedocs.io/) - 纯 Python 全文检索库

---

<p align="center">
  <b>引典</b> - 让古籍研究更高效
</p>

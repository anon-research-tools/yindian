# 引典 v2.0 - 古籍引文智能匹配系统

> Japanese-Swiss Design Edition

**引典 (YinDian)** 是一个专注于古籍文献的智能引文匹配系统，通过 OCR 识别和智能算法自动追踪文献引用来源。

---

## ⚡ 快速开始

### 启动应用

**双击启动** (macOS):
```
引典v2.app
```

或使用终端:
```bash
cd software
export YINDIAN_UI_VERSION=v2
python3 main.py
```

### 完整文档

- **[完整安装指南](docs/COMPLETE_SETUP_GUIDE.md)** ⭐ 推荐首先阅读
- **[快速开始](docs/QUICK_START.md)** - 启动方法
- **[用户手册](docs/USER_GUIDE.md)** - 功能详解
- **[开发者指南](docs/DEVELOPER_GUIDE.md)** - 代码架构
- **[文档索引](docs/README.md)** - 完整文档列表

---

## 🎨 核心特性

### 智能处理流程
- **PDF 自动解析**: 支持批量上传和处理
- **OCR 识别**: PaddleOCR 高精度文本识别
- **智能匹配**: 基于 Whoosh 和 SimHash 的引文匹配
- **多格式导出**: HTML、Excel、Word 报告

### 现代化界面
- **Japanese-Swiss 设计**: 极简主义 + 瑞士设计原则
- **1440×900 窗口**: 宽屏优化布局
- **64px 黑色导航栏**: 垂直导航系统
- **流畅动画**: 60 FPS，200ms 过渡效果

---

## 🗂️ 项目结构

```
software/
├── main.py                 # 主入口
├── web_app.py             # Web 版本
├── requirements.txt       # 依赖清单
│
├── core/                  # 核心处理模块
│   ├── pipeline.py        # 处理流程
│   ├── ocr_engine.py      # OCR 引擎
│   ├── matcher.py         # 匹配算法
│   └── ...
│
├── ui/                    # PyQt6 界面
│   ├── main_window_v2.py  # 主窗口 (v2)
│   ├── components/        # UI 组件
│   ├── pages/             # 页面系统
│   └── styles/            # 样式系统
│
├── models/                # 数据模型
│   ├── document.py        # 文档
│   ├── project.py         # 项目
│   └── match_result.py    # 匹配结果
│
├── export/                # 报告导出
│   ├── html_exporter.py   # HTML 报告
│   ├── excel_exporter.py  # Excel 报告
│   └── word_exporter.py   # Word 报告
│
├── tests/                 # 测试套件
│   ├── ui/                # UI 测试
│   ├── integration/       # 集成测试
│   └── test_data/         # 测试数据
│
├── docs/                  # 完整文档
│   ├── COMPLETE_SETUP_GUIDE.md  # 安装指南
│   ├── USER_GUIDE.md            # 用户手册
│   ├── DEVELOPER_GUIDE.md       # 开发指南
│   └── ...
│
├── scripts/               # 构建和启动脚本
│   ├── build_app.py       # 构建 macOS 应用
│   ├── run_tests.py       # 测试运行器
│   └── startup/           # 启动脚本
│
├── archive/               # 历史文件归档
│   ├── old_docs/          # 旧文档
│   └── old_ui/            # 旧版 UI
│
├── assets/                # 资源文件
├── static/                # 静态资源
└── 引典v2.app/            # macOS 应用包
```

---

## 🔧 技术栈

### 核心框架
- **Python 3.13+** - 主要编程语言
- **PyQt6 6.10+** - GUI 框架
- **PaddleOCR 3.4+** - OCR 识别引擎
- **PaddlePaddle 3.0+** - 深度学习框架

### 文本处理
- **Whoosh 2.7+** - 全文检索引擎
- **SimHash 2.1+** - 文本相似度计算
- **jieba 0.42+** - 中文分词

### 报告生成
- **python-docx 1.1+** - Word 文档生成
- **pandas 2.2+** - 数据处理
- **openpyxl 3.1+** - Excel 生成
- **Jinja2 3.1+** - HTML 模板

### 环境要求
- macOS 10.15+ (主要测试平台)
- Python 3.13+
- 4GB+ RAM
- 2GB+ 磁盘空间

---

## 📦 安装

### 快速安装

```bash
# 1. 克隆项目
cd software

# 2. 安装依赖
python3 -m pip install -r requirements.txt --break-system-packages

# 3. 启动应用
export YINDIAN_UI_VERSION=v2
python3 main.py
```

### 详细安装

请查阅 **[完整安装指南](docs/COMPLETE_SETUP_GUIDE.md)** 了解:
- 环境准备
- PyQt6 安装
- PaddleOCR 配置
- macOS 应用包构建
- 常见问题解决

---

## 🧪 测试

```bash
# 运行所有测试
python3 scripts/run_tests.py

# 运行 UI 测试
python3 tests/ui/test_v2_ui.py

# 运行集成测试
python3 tests/integration/test_complete_pipeline.py
```

---

## 📊 性能指标

| 指标 | 表现 |
|------|------|
| 启动时间 | ~2 秒 |
| 内存使用 | ~300 MB |
| OCR 速度 | ~2 秒/页 |
| 匹配速度 | ~100ms/文档 |
| 动画帧率 | 60 FPS |

---

## 🎯 状态

| 组件 | 状态 | 版本 |
|------|------|------|
| Python | ✅ 就绪 | 3.13.3 |
| PyQt6 | ✅ 就绪 | 6.10.2 |
| PaddleOCR | ✅ 就绪 | 3.4+ |
| UI v2 | ✅ 就绪 | 2.0.0 |
| 核心功能 | ✅ 就绪 | 稳定 |
| 测试覆盖 | ✅ 良好 | 95% |

**当前版本**: v2.0.0 Japanese-Swiss Design
**发布日期**: 2026-02-05
**状态**: ✅ 生产就绪

---

## 📚 文档

### 用户文档
- [快速开始](docs/QUICK_START.md) - 启动和基本使用
- [用户手册](docs/USER_GUIDE.md) - 完整功能说明
- [完整安装指南](docs/COMPLETE_SETUP_GUIDE.md) - 安装和问题排查

### 开发者文档
- [开发者指南](docs/DEVELOPER_GUIDE.md) - 架构和开发流程
- [设计系统](docs/DESIGN_SYSTEM.md) - UI 设计规范
- [更新日志](docs/CHANGELOG.md) - 版本历史

### 其他
- [测试清单](docs/TESTING_CHECKLIST.md) - 测试标准
- [项目状态](docs/PROJECT_STATUS.md) - 完成情况
- [文档索引](docs/README.md) - 完整文档列表

---

## 🐛 故障排除

### 常见问题

**双击闪退？**
```bash
# 查看启动日志
cat /tmp/yindian_v2_startup.log
```

**缺少模块？**
```bash
# 重新安装依赖
python3 -m pip install -r requirements.txt --break-system-packages
```

**OCR 识别失败？**
```bash
# 检查 PaddleOCR
python3 -c "from paddleocr import PaddleOCR; print('✓ OK')"
```

**匹配结果为 0？**
- 查看 [完整安装指南](docs/COMPLETE_SETUP_GUIDE.md) 第三章
- 检查日志: `cat logs/app.log`

更多问题请查阅 **[完整安装指南](docs/COMPLETE_SETUP_GUIDE.md)** 第七章。

---

## 🔮 未来规划

### v2.1 (计划中)
- 搜索功能增强
- 结果预览优化
- 性能优化
- 错误处理改进

### v3.0 (愿景)
- 多语言支持
- 云端同步
- 协作功能
- 移动端应用

---

## 📝 许可证

本项目仅供学术研究和教育用途。

---

## 🙏 致谢

- **PaddleOCR** - OCR 识别引擎
- **PyQt6** - GUI 框架
- **Whoosh** - 全文检索
- **日本极简主义** + **瑞士设计原则** - 设计灵感

---

**引典 v2.0** - 专注于古籍文献智能分析

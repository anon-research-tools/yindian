# 引典 v2.0 - 文档索引

欢迎查阅引典项目的完整文档！

---

## 📚 快速导航

### 🚀 新手入门

1. **[完整安装与修复指南](COMPLETE_SETUP_GUIDE.md)** ⭐ 推荐首先阅读
   - 项目背景和技术栈
   - 详细的安装步骤
   - 所有已知问题和解决方案
   - 测试验证方法
   - 故障排除指南

2. **[快速开始](QUICK_START.md)**
   - 3 种启动方式
   - 首次使用指南

### 📖 用户文档

3. **[用户指南](USER_GUIDE.md)**
   - 完整功能介绍
   - 操作步骤详解
   - 常见问题解答

4. **[项目状态](PROJECT_STATUS.md)**
   - 项目完成情况
   - 版本历史

### 🛠️ 开发者文档

5. **[开发者指南](DEVELOPER_GUIDE.md)**
   - 代码架构
   - 开发环境配置
   - 贡献指南

6. **[设计系统](DESIGN_SYSTEM.md)**
   - Japanese-Swiss 设计规范
   - 组件设计原则
   - 颜色和字体系统

7. **[更新日志](CHANGELOG.md)**
   - 版本更新记录
   - 实施日志

### 🧪 测试文档

8. **[测试清单](TESTING_CHECKLIST.md)**
   - 功能测试清单
   - 性能测试标准
   - 验收标准

---

## 🔍 按需查找

### 遇到问题？

| 问题类型 | 推荐文档 | 章节 |
|---------|---------|------|
| 安装失败 | [完整安装指南](COMPLETE_SETUP_GUIDE.md) | 二、初始安装 |
| 双击闪退 | [完整安装指南](COMPLETE_SETUP_GUIDE.md) | 三、问题 2 |
| OCR 识别失败 | [完整安装指南](COMPLETE_SETUP_GUIDE.md) | 三、问题 4-5 |
| 匹配结果为 0 | [完整安装指南](COMPLETE_SETUP_GUIDE.md) | 三、问题 1, 3 |
| 界面显示异常 | [用户指南](USER_GUIDE.md) | 故障排除 |
| 如何使用功能 | [用户指南](USER_GUIDE.md) | 核心功能 |

### 想要开发？

| 任务 | 推荐文档 | 章节 |
|------|---------|------|
| 了解架构 | [开发者指南](DEVELOPER_GUIDE.md) | 系统架构 |
| 添加新功能 | [开发者指南](DEVELOPER_GUIDE.md) | 开发流程 |
| 修改 UI | [设计系统](DESIGN_SYSTEM.md) | 组件系统 |
| 运行测试 | [测试清单](TESTING_CHECKLIST.md) | 测试流程 |

---

## 📋 文档结构

```
docs/
├── README.md                    # 本文件 - 文档索引
├── COMPLETE_SETUP_GUIDE.md     # ⭐ 完整安装与修复指南
├── QUICK_START.md              # 快速开始
├── USER_GUIDE.md               # 用户指南
├── DEVELOPER_GUIDE.md          # 开发者指南
├── DESIGN_SYSTEM.md            # 设计系统
├── CHANGELOG.md                # 更新日志
├── PROJECT_STATUS.md           # 项目状态
└── TESTING_CHECKLIST.md        # 测试清单
```

---

## 🎯 推荐阅读路径

### 路径 1: 新用户（只想使用）

1. [完整安装指南](COMPLETE_SETUP_GUIDE.md) - 了解如何安装
2. [快速开始](QUICK_START.md) - 学习如何启动
3. [用户指南](USER_GUIDE.md) - 掌握核心功能

### 路径 2: 开发者（想要改进）

1. [完整安装指南](COMPLETE_SETUP_GUIDE.md) - 了解架构和问题
2. [开发者指南](DEVELOPER_GUIDE.md) - 学习代码结构
3. [设计系统](DESIGN_SYSTEM.md) - 理解设计原则
4. [更新日志](CHANGELOG.md) - 查看历史变更

### 路径 3: 调试者（遇到问题）

1. [完整安装指南](COMPLETE_SETUP_GUIDE.md) - 第三、七章
2. [用户指南](USER_GUIDE.md) - 故障排除章节
3. [测试清单](TESTING_CHECKLIST.md) - 验证功能

---

## 💡 文档维护

### 如何更新文档

1. 所有文档使用 Markdown 格式
2. 遵循清晰的标题层级
3. 包含代码示例和命令
4. 更新后记得修改文档顶部的日期

### 文档规范

- **标题**: 使用 `#` 到 `####` 层级
- **代码块**: 使用 ` ```bash ` 或 ` ```python `
- **强调**: 使用 `**粗体**` 和 `*斜体*`
- **链接**: 使用相对路径 `[文本](文件.md)`
- **表格**: 对齐清晰，便于阅读
- **Emoji**: 适度使用，增强可读性

---

## 📞 获取帮助

### 文档没有解决你的问题？

1. 查看 [完整安装指南](COMPLETE_SETUP_GUIDE.md) 的故障排除章节
2. 检查日志文件: `/tmp/yindian_v2_startup.log`
3. 查看应用日志: `logs/app.log`

### 发现文档错误？

请在项目中提出 issue 或直接更新文档。

---

**版本**: v2.0.0
**最后更新**: 2026-02-05
**维护者**: 引典开发团队

# 引典 (YinDian) v2.0.0

古籍引文匹配软件 - Ancient Chinese Citation Matching Software

## 系统要求

| 平台 | 最低要求 |
|------|----------|
| macOS | 10.15+ (Catalina), Python 3.9+ |
| Windows | Windows 10+, Python 3.9+ |
| Linux | Ubuntu 20.04+/Fedora 33+, Python 3.9+ |

**共同要求:**
- 网络连接（首次运行时需要下载依赖）
- 约 2GB 磁盘空间（用于依赖安装）

## 使用说明

### macOS
1. 解压 `引典_v2.0.0_macOS.zip`
2. 双击 `引典.app` 运行
3. 首次运行会自动安装依赖（约 5-10 分钟）

**注意:** 首次打开可能提示"无法验证开发者"，请右键点击 → 打开 → 打开

### Windows
1. 解压 `引典_v2.0.0_Windows.zip`
2. 双击 `启动引典.bat` 运行
3. 首次运行会自动安装依赖（约 5-10 分钟）

**注意:**
- 请确保已安装 Python 3.9+，并在安装时勾选 "Add Python to PATH"
- 下载 Python: https://www.python.org/downloads/

### Linux
1. 解压 `引典_v2.0.0_Linux.tar.gz`
   ```
   tar -xzf 引典_v2.0.0_Linux.tar.gz
   ```
2. 运行启动脚本
   ```
   cd 引典_Linux
   ./启动引典.sh
   ```
3. 首次运行会自动安装依赖（约 5-10 分钟）

**注意:** 可能需要先安装系统依赖:

Ubuntu/Debian:
```
sudo apt update
sudo apt install python3-dev python3-venv libgl1 libxcb-cursor0
```

Fedora/RHEL:
```
sudo dnf install python3-devel mesa-libGL xcb-util-cursor
```

Arch Linux:
```
sudo pacman -S python python-pip mesa libxcb
```

## 常见问题

### Q: 安装依赖时卡住或失败怎么办？
A: 检查网络连接，使用稳定的网络环境。可以查看安装日志文件 `install.log` 了解详情。

### Q: macOS 提示"无法验证开发者"？
A: 右键点击应用 → 打开 → 在弹出对话框中点击"打开"

### Q: Windows 提示"Windows 保护了你的电脑"？
A: 点击"更多信息" → "仍要运行"

### Q: Linux 下 Qt 显示问题？
A: 尝试安装 Qt6 开发库，或设置环境变量:
```
export QT_QPA_PLATFORM=xcb
```

## 技术支持

如有问题，请联系开发者或提交 Issue。

---
© 2026 引典开发团队

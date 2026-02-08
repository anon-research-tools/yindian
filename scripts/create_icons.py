#!/usr/bin/env python3
"""
引典 - 应用图标生成器
生成 PNG, ICNS (macOS), ICO (Windows) 格式图标
"""
import os
import sys
import subprocess
import tempfile
import shutil

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print("正在安装 Pillow...")
    subprocess.run([sys.executable, "-m", "pip", "install", "Pillow"], check=True)
    from PIL import Image, ImageDraw, ImageFont


def create_base_icon(size: int = 512) -> Image.Image:
    """
    创建基础图标

    设计:
    - 红色圆角矩形背景 (#DC2626)
    - 白色「引」字居中
    """
    # 创建图像 (RGBA支持透明度)
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 背景颜色
    bg_color = (220, 38, 38, 255)  # #DC2626 红色
    text_color = (255, 255, 255, 255)  # 白色

    # 圆角矩形参数
    corner_radius = size // 5  # 20% 圆角

    # 绘制圆角矩形背景
    draw.rounded_rectangle(
        [(0, 0), (size - 1, size - 1)],
        radius=corner_radius,
        fill=bg_color
    )

    # 查找中文字体
    font_paths = [
        # macOS 字体
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/Library/Fonts/Arial Unicode.ttf",
        # Linux 字体
        "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        # Windows 字体
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simsun.ttc",
    ]

    font = None
    font_size = int(size * 0.6)  # 字体大小为图标的60%

    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                font = ImageFont.truetype(font_path, font_size)
                print(f"使用字体: {font_path}")
                break
            except Exception:
                continue

    if font is None:
        # 使用默认字体 (可能不支持中文)
        print("警告: 未找到中文字体，使用默认字体")
        font = ImageFont.load_default()

    # 绘制「引」字
    text = "引"

    # 获取文字边界框来居中
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    # 计算居中位置
    x = (size - text_width) // 2 - bbox[0]
    y = (size - text_height) // 2 - bbox[1]

    # 绘制文字
    draw.text((x, y), text, fill=text_color, font=font)

    return img


def save_png(img: Image.Image, output_path: str):
    """保存PNG格式"""
    img.save(output_path, "PNG")
    print(f"已创建: {output_path}")


def save_ico(img: Image.Image, output_path: str):
    """保存ICO格式 (Windows)"""
    # ICO需要多种尺寸
    sizes = [16, 24, 32, 48, 64, 128, 256]
    icons = []

    for s in sizes:
        resized = img.resize((s, s), Image.Resampling.LANCZOS)
        icons.append(resized)

    # 保存ICO (使用最大的作为基础，包含所有尺寸)
    icons[0].save(
        output_path,
        format='ICO',
        sizes=[(s, s) for s in sizes],
        append_images=icons[1:]
    )
    print(f"已创建: {output_path}")


def save_icns(img: Image.Image, output_path: str):
    """保存ICNS格式 (macOS)"""
    # 检查是否在macOS上
    if sys.platform != "darwin":
        print("跳过ICNS: 需要macOS环境")
        return False

    # 创建临时目录用于iconutil
    temp_dir = tempfile.mkdtemp()
    iconset_dir = os.path.join(temp_dir, "icon.iconset")
    os.makedirs(iconset_dir)

    try:
        # ICNS需要的尺寸
        sizes = {
            'icon_16x16.png': 16,
            'icon_16x16@2x.png': 32,
            'icon_32x32.png': 32,
            'icon_32x32@2x.png': 64,
            'icon_64x64.png': 64,
            'icon_64x64@2x.png': 128,
            'icon_128x128.png': 128,
            'icon_128x128@2x.png': 256,
            'icon_256x256.png': 256,
            'icon_256x256@2x.png': 512,
            'icon_512x512.png': 512,
            'icon_512x512@2x.png': 1024,
        }

        for filename, size in sizes.items():
            # 如果需要的尺寸大于原始图像，跳过
            if size > img.size[0]:
                # 对于1024尺寸，放大图像
                if size == 1024:
                    resized = img.resize((size, size), Image.Resampling.LANCZOS)
                else:
                    continue
            else:
                resized = img.resize((size, size), Image.Resampling.LANCZOS)

            resized.save(os.path.join(iconset_dir, filename), "PNG")

        # 使用iconutil转换
        result = subprocess.run(
            ["iconutil", "-c", "icns", iconset_dir, "-o", output_path],
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            print(f"已创建: {output_path}")
            return True
        else:
            print(f"iconutil错误: {result.stderr}")
            return False

    finally:
        # 清理临时目录
        shutil.rmtree(temp_dir)


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    assets_dir = os.path.join(script_dir, "assets")

    # 确保assets目录存在
    os.makedirs(assets_dir, exist_ok=True)

    print("=" * 50)
    print("引典 - 应用图标生成器")
    print("=" * 50)

    # 创建基础512x512图标
    print("\n正在生成图标...")
    base_icon = create_base_icon(512)

    # 保存各种格式
    png_path = os.path.join(assets_dir, "icon.png")
    ico_path = os.path.join(assets_dir, "icon.ico")
    icns_path = os.path.join(assets_dir, "icon.icns")

    # 同时复制到软件根目录 (build_app.py 需要)
    root_ico_path = os.path.join(script_dir, "icon.ico")
    root_icns_path = os.path.join(script_dir, "icon.icns")

    print()

    # PNG
    save_png(base_icon, png_path)

    # ICO (Windows)
    save_ico(base_icon, ico_path)
    shutil.copy(ico_path, root_ico_path)
    print(f"已复制到: {root_ico_path}")

    # ICNS (macOS)
    if save_icns(base_icon, icns_path):
        shutil.copy(icns_path, root_icns_path)
        print(f"已复制到: {root_icns_path}")

    print("\n" + "=" * 50)
    print("图标生成完成!")
    print("=" * 50)
    print(f"\n文件位置:")
    print(f"  PNG:  {png_path}")
    print(f"  ICO:  {ico_path}")
    if os.path.exists(icns_path):
        print(f"  ICNS: {icns_path}")


if __name__ == "__main__":
    main()

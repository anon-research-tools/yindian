#!/usr/bin/env python3
"""
生成匹配报告脚本
用于手动为项目生成 HTML/Excel/Word 报告
"""
import sys
import os

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.project import ProjectManager
from models.document import DocumentManager
from models.match_result import MatchResultManager
from export.html_report import HTMLReportGenerator
from export.excel_report import ExcelReportGenerator
from export.word_report import WordReportGenerator


def generate_reports_for_project(project_dir: str, formats: list = None):
    """
    为指定项目生成报告

    Args:
        project_dir: 项目目录
        formats: 报告格式列表，可选 ['html', 'excel', 'word']，默认为 ['html']
    """
    if formats is None:
        formats = ['html']

    # 加载项目
    pm = ProjectManager()
    project = pm.load_project(project_dir)

    if not project:
        print(f"❌ 无法加载项目: {project_dir}")
        return False

    print(f"📁 项目: {project.name}")
    print(f"📍 位置: {project.project_dir}")

    # 获取匹配结果
    match_manager = MatchResultManager(project.db_path)
    matches = match_manager.get_all_matches()
    print(f"📊 匹配结果: {len(matches)} 个")

    if len(matches) == 0:
        print("⚠️  没有匹配结果，无需生成报告")
        return False

    generated = []

    # 生成 HTML 报告
    if 'html' in formats:
        try:
            html_gen = HTMLReportGenerator(project)
            html_path = html_gen.generate()
            print(f"✓ HTML 报告: {html_path}")
            generated.append(html_path)
        except Exception as e:
            print(f"❌ HTML 报告生成失败: {e}")

    # 生成 Excel 报告
    if 'excel' in formats:
        try:
            excel_gen = ExcelReportGenerator(project)
            excel_path = excel_gen.generate()
            print(f"✓ Excel 报告: {excel_path}")
            generated.append(excel_path)
        except Exception as e:
            print(f"❌ Excel 报告生成失败: {e}")

    # 生成 Word 报告
    if 'word' in formats:
        try:
            word_gen = WordReportGenerator(project)
            word_path = word_gen.generate()
            print(f"✓ Word 报告: {word_path}")
            generated.append(word_path)
        except Exception as e:
            print(f"❌ Word 报告生成失败: {e}")

    # 打开第一个生成的报告
    if generated:
        print(f"\n🚀 打开报告: {generated[0]}")
        os.system(f'open "{generated[0]}"')

    return True


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description='为引典项目生成匹配报告')
    parser.add_argument('project_dir', nargs='?', help='项目目录路径（如果不指定则处理最新项目）')
    parser.add_argument('--format', '-f', nargs='+',
                        choices=['html', 'excel', 'word'],
                        default=['html'],
                        help='报告格式（默认: html）')
    parser.add_argument('--latest', '-l', action='store_true',
                        help='处理最新项目')

    args = parser.parse_args()

    # 确定项目目录
    project_dir = args.project_dir

    if args.latest or not project_dir:
        # 查找最新项目
        pm = ProjectManager()
        projects = pm.list_projects()

        if not projects:
            print("❌ 没有找到任何项目")
            return 1

        # 按创建时间排序，取最新的
        projects.sort(key=lambda p: p.created_at, reverse=True)
        project = projects[0]
        project_dir = project.project_dir
        print(f"🔍 使用最新项目: {project.name}")

    # 生成报告
    success = generate_reports_for_project(project_dir, args.format)

    return 0 if success else 1


if __name__ == '__main__':
    sys.exit(main())

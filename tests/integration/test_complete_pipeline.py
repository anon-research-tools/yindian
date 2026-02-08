#!/usr/bin/env python3
"""
完整流水线测试脚本
测试从文件上传到匹配结果的完整流程
"""
import sys
import os
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from models.project import ProjectManager
from models.document import DocumentType, DocumentManager
from core.pipeline import ProcessingPipeline
from core.logging_config import get_logger

logger = get_logger("test_pipeline")

def test_complete_pipeline():
    """测试完整的处理流水线"""

    print("=" * 60)
    print("引典完整流水线测试")
    print("=" * 60)

    # 1. 创建项目
    print("\n[1/6] 创建测试项目...")
    pm = ProjectManager()
    project = pm.create_project("完整测试_pipeline")
    print(f"✓ 项目已创建: {project.name}")
    print(f"  项目目录: {project.project_dir}")

    # 2. 添加文档
    print("\n[2/6] 添加测试文档...")

    # 查找测试文件
    test_dir = Path(__file__).parent / "test"
    source_files = list((test_dir / "原书A-test").glob("*.pdf"))
    target_files = list((test_dir / "古籍群B-test").glob("*.pdf"))

    if not source_files:
        print("❌ 错误: 未找到原书测试文件")
        return False

    if not target_files:
        print("❌ 错误: 未找到古籍测试文件")
        return False

    # 使用第一个文件作为测试（更快）
    source_file = str(source_files[0])
    target_file = str(target_files[0])

    print(f"  原书: {Path(source_file).name}")
    print(f"  古籍: {Path(target_file).name}")

    # 3. 初始化 Pipeline
    print("\n[3/6] 初始化处理流水线...")
    pipeline = ProcessingPipeline(project, ocr_engine="paddle")

    # 添加进度回调
    def progress_callback(stage, current, total, message):
        if total > 0:
            percent = (current / total) * 100
            print(f"  [{stage}] {current}/{total} ({percent:.1f}%) - {message}")
        else:
            print(f"  [{stage}] {message}")

    pipeline.set_progress_callback(progress_callback)
    print("✓ Pipeline 已初始化")

    # 4. 添加文档到项目
    print("\n[4/6] 添加文档到项目...")
    doc_manager = DocumentManager(project.db_path)

    # 添加原书
    source_doc = doc_manager.add_document(
        file_path=source_file,
        doc_type=DocumentType.SOURCE
    )
    print(f"✓ 已添加原书: {source_doc.file_name} ({source_doc.page_count} 页)")

    # 添加古籍
    target_doc = doc_manager.add_document(
        file_path=target_file,
        doc_type=DocumentType.TARGET
    )
    print(f"✓ 已添加古籍: {target_doc.file_name} ({target_doc.page_count} 页)")

    # 5. 运行完整流水线
    print("\n[5/6] 运行完整处理流程...")
    print("  (这可能需要几分钟，请耐心等待...)")
    print()

    try:
        success = pipeline.run_full_pipeline()

        if not success:
            print("\n❌ 处理流程失败")
            return False

        print("\n✓ 处理流程完成")

    except Exception as e:
        print(f"\n❌ 处理过程中出错: {e}")
        import traceback
        traceback.print_exc()
        return False

    # 6. 检查结果
    print("\n[6/6] 检查匹配结果...")

    from models.match_result import MatchResultManager
    match_manager = MatchResultManager(project.db_path)

    matches = match_manager.get_all_matches()
    print(f"\n✓ 找到 {len(matches)} 个匹配结果")

    if len(matches) > 0:
        print("\n前 5 个匹配结果:")
        for i, match in enumerate(matches[:5], 1):
            print(f"\n  {i}. 匹配 #{match.id}")
            print(f"     原文: {match.source_text[:50]}...")
            print(f"     古籍: {match.target_text[:50]}...")
            print(f"     相似度: {match.similarity:.2%}")
    else:
        print("\n⚠️  警告: 没有找到匹配结果")
        print("  可能原因:")
        print("  1. 两个文档内容确实不相关")
        print("  2. OCR 质量不够好")
        print("  3. 匹配阈值设置过高")

        # 检查 OCR 是否有输出
        ocr_dir = Path(project.project_dir) / "ocr"
        ocr_files = list(ocr_dir.glob("*.json"))
        print(f"\n  OCR 文件数: {len(ocr_files)}")

        if len(ocr_files) == 0:
            print("  ❌ 没有 OCR 输出文件！OCR 可能失败了")
            return False

    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    print(f"项目名称: {project.name}")
    print(f"项目路径: {project.project_dir}")
    print(f"原书文档: {source_doc.file_name} ({source_doc.page_count} 页)")
    print(f"古籍文档: {target_doc.file_name} ({target_doc.page_count} 页)")
    print(f"匹配结果: {len(matches)} 个")
    print(f"\n状态: {'✓ 成功' if len(matches) > 0 else '⚠️  部分成功（无匹配）'}")
    print("=" * 60)

    return len(matches) > 0


if __name__ == "__main__":
    try:
        success = test_complete_pipeline()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  测试被用户中断")
        sys.exit(2)
    except Exception as e:
        print(f"\n\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

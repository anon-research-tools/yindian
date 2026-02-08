#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
引典 - 完整测试脚本
测试全部测试数据，记录速度、错误和问题
"""
import os
import sys
import time
import json
import traceback
from datetime import datetime

# 设置环境变量
os.environ['PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK'] = 'True'

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models.project import Project, ProjectManager
from models.document import Document, DocumentType, DocumentManager
from models.match_result import MatchResult, MatchResultManager
from core.pdf_extractor import PDFExtractor
from core.ocr_engine import OCREngine
from core.whoosh_index import WhooshIndex
from core.simhash_index import SimHashIndex
from core.matcher import MultiStrategyMatcher
from export.html_report import HTMLReportGenerator
from export.excel_report import ExcelReportGenerator
from export.word_report import WordReportGenerator


class TestRunner:
    """完整测试运行器"""

    def __init__(self, test_dir: str, output_dir: str):
        self.test_dir = test_dir
        self.output_dir = output_dir
        self.log_file = os.path.join(output_dir, "test_log.txt")
        self.stats = {
            "start_time": None,
            "end_time": None,
            "stages": {},
            "errors": [],
            "warnings": [],
            "pdf_stats": {},
            "ocr_stats": {},
            "match_stats": {},
        }

    def log(self, message: str, level: str = "INFO"):
        """记录日志"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_line = f"[{timestamp}] [{level}] {message}"
        print(log_line)

        os.makedirs(os.path.dirname(self.log_file), exist_ok=True)
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(log_line + "\n")

    def log_error(self, message: str, exc: Exception = None):
        """记录错误"""
        self.stats["errors"].append({
            "time": datetime.now().isoformat(),
            "message": message,
            "exception": str(exc) if exc else None,
            "traceback": traceback.format_exc() if exc else None,
        })
        self.log(message, "ERROR")
        if exc:
            self.log(traceback.format_exc(), "ERROR")

    def log_warning(self, message: str):
        """记录警告"""
        self.stats["warnings"].append({
            "time": datetime.now().isoformat(),
            "message": message,
        })
        self.log(message, "WARNING")

    def time_stage(self, stage_name: str):
        """计时装饰器"""
        class Timer:
            def __init__(timer_self):
                timer_self.start = None

            def __enter__(timer_self):
                timer_self.start = time.time()
                self.log(f"开始: {stage_name}")
                return timer_self

            def __exit__(timer_self, *args):
                elapsed = time.time() - timer_self.start
                self.stats["stages"][stage_name] = elapsed
                self.log(f"完成: {stage_name} (耗时 {elapsed:.1f}秒)")

        return Timer()

    def run(self):
        """运行完整测试"""
        self.stats["start_time"] = datetime.now().isoformat()
        self.log("=" * 60)
        self.log("引典 - 完整测试开始")
        self.log("=" * 60)

        try:
            # 1. 创建项目
            project = self._create_project()

            # 2. 处理古籍PDF（目标文档）
            target_docs = self._process_target_pdfs(project)

            # 3. 构建索引
            self._build_index(project)

            # 4. 处理原书PDF（源文档）
            source_docs = self._process_source_pdfs(project)

            # 5. 执行匹配
            self._run_matching(project, source_docs)

            # 6. 生成报告
            self._generate_reports(project)

            # 7. 输出统计
            self._print_summary()

        except Exception as e:
            self.log_error(f"测试失败: {e}", e)

        finally:
            self.stats["end_time"] = datetime.now().isoformat()
            self._save_stats()

    def _create_project(self) -> Project:
        """创建测试项目"""
        with self.time_stage("创建项目"):
            manager = ProjectManager(self.output_dir)
            project = manager.create_project("红雨楼尺牍测试")
            self.log(f"项目目录: {project.project_dir}")
            return project

    def _process_target_pdfs(self, project: Project) -> list:
        """处理古籍PDF（目标文档）"""
        target_dir = os.path.join(self.test_dir, "古籍群B-test")
        pdf_files = sorted([f for f in os.listdir(target_dir) if f.endswith('.pdf')])

        self.log(f"\n找到 {len(pdf_files)} 个古籍PDF")

        doc_manager = DocumentManager(project.db_path)
        extractor = PDFExtractor(dpi=100)  # 使用100 DPI进一步加速
        ocr = OCREngine()

        all_docs = []
        all_ocr_texts = []

        for pdf_file in pdf_files:
            pdf_path = os.path.join(target_dir, pdf_file)
            self.log(f"\n处理: {pdf_file}")

            # 添加文档记录
            doc = Document(
                type=DocumentType.TARGET,
                name=pdf_file,
                path=pdf_path
            )
            doc = doc_manager.add_document(doc)
            all_docs.append(doc)

            # 提取页面
            with self.time_stage(f"PDF提取 - {pdf_file}"):
                try:
                    img_dir = os.path.join(project.project_dir, "images", f"target_{doc.id}")
                    os.makedirs(img_dir, exist_ok=True)

                    page_count = extractor.get_page_count(pdf_path)
                    self.stats["pdf_stats"][pdf_file] = {"pages": page_count}
                    self.log(f"  总页数: {page_count}")

                    images = extractor.extract_pages(pdf_path, img_dir)
                    self.log(f"  提取图片: {len(images)}")

                except Exception as e:
                    self.log_error(f"PDF提取失败: {pdf_file}", e)
                    continue

            # OCR识别
            with self.time_stage(f"OCR识别 - {pdf_file}"):
                try:
                    ocr_dir = os.path.join(project.project_dir, "ocr", f"target_{doc.id}")
                    os.makedirs(ocr_dir, exist_ok=True)

                    success_count = 0
                    total_chars = 0

                    for img in images:
                        result = ocr.ocr_image(img.image_path, page_num=img.page_num)

                        if result.success and result.text.strip():
                            all_ocr_texts.append({
                                "pdf_id": doc.id,
                                "page": img.page_num,
                                "text": result.text
                            })
                            success_count += 1
                            total_chars += result.text_length

                            # 保存OCR结果
                            txt_path = os.path.join(ocr_dir, f"page_{img.page_num:04d}.txt")
                            with open(txt_path, "w", encoding="utf-8") as f:
                                f.write(result.text)
                        else:
                            if result.error:
                                self.log_warning(f"OCR失败 第{img.page_num}页: {result.error}")

                    self.stats["ocr_stats"][pdf_file] = {
                        "success": success_count,
                        "total": len(images),
                        "chars": total_chars
                    }
                    self.log(f"  识别成功: {success_count}/{len(images)} 页, 共 {total_chars} 字")

                except Exception as e:
                    self.log_error(f"OCR失败: {pdf_file}", e)

        # 保存OCR文本供后续使用
        self._ocr_texts = all_ocr_texts
        return all_docs

    def _build_index(self, project: Project):
        """构建索引"""
        if not hasattr(self, '_ocr_texts') or not self._ocr_texts:
            self.log_error("没有OCR文本可供索引")
            return

        index_dir = os.path.join(project.project_dir, "index")
        os.makedirs(index_dir, exist_ok=True)

        # Whoosh索引
        with self.time_stage("构建Whoosh索引"):
            try:
                whoosh = WhooshIndex(os.path.join(index_dir, "whoosh"))
                w_count = whoosh.build_from_docs(
                    self._ocr_texts,
                    window_size=60,
                    stride=30
                )
                self.stats["whoosh_fragments"] = w_count
                self.log(f"  Whoosh片段数: {w_count}")
            except Exception as e:
                self.log_error("Whoosh索引构建失败", e)

        # SimHash索引
        with self.time_stage("构建SimHash索引"):
            try:
                simhash = SimHashIndex(os.path.join(index_dir, "simhash"))
                s_count = simhash.build_from_docs(
                    self._ocr_texts,
                    window_size=60,
                    stride=30
                )
                simhash.save()
                self.stats["simhash_fragments"] = s_count
                self.log(f"  SimHash片段数: {s_count}")
            except Exception as e:
                self.log_error("SimHash索引构建失败", e)

    def _process_source_pdfs(self, project: Project) -> list:
        """处理原书PDF（源文档）"""
        source_dir = os.path.join(self.test_dir, "原书A-test")
        pdf_files = sorted([f for f in os.listdir(source_dir) if f.endswith('.pdf')])

        self.log(f"\n找到 {len(pdf_files)} 个原书PDF")

        doc_manager = DocumentManager(project.db_path)
        extractor = PDFExtractor(dpi=100)
        ocr = OCREngine()

        all_docs = []
        source_ocr_texts = []

        for pdf_file in pdf_files:
            pdf_path = os.path.join(source_dir, pdf_file)
            self.log(f"\n处理: {pdf_file}")

            # 添加文档记录
            doc = Document(
                type=DocumentType.SOURCE,
                name=pdf_file,
                path=pdf_path
            )
            doc = doc_manager.add_document(doc)
            all_docs.append(doc)

            # 提取和OCR
            with self.time_stage(f"处理原书 - {pdf_file}"):
                try:
                    img_dir = os.path.join(project.project_dir, "images", f"source_{doc.id}")
                    os.makedirs(img_dir, exist_ok=True)

                    page_count = extractor.get_page_count(pdf_path)
                    self.log(f"  总页数: {page_count}")

                    images = extractor.extract_pages(pdf_path, img_dir)

                    ocr_dir = os.path.join(project.project_dir, "ocr", f"source_{doc.id}")
                    os.makedirs(ocr_dir, exist_ok=True)

                    for img in images:
                        result = ocr.ocr_image(img.image_path, page_num=img.page_num)

                        if result.success and result.text.strip():
                            source_ocr_texts.append({
                                "doc_id": doc.id,
                                "page": img.page_num,
                                "text": result.text
                            })

                            txt_path = os.path.join(ocr_dir, f"page_{img.page_num:04d}.txt")
                            with open(txt_path, "w", encoding="utf-8") as f:
                                f.write(result.text)

                    self.log(f"  OCR完成: {len([t for t in source_ocr_texts if t['doc_id'] == doc.id])} 页")

                except Exception as e:
                    self.log_error(f"原书处理失败: {pdf_file}", e)

        self._source_ocr_texts = source_ocr_texts
        return all_docs

    def _run_matching(self, project: Project, source_docs: list):
        """执行匹配"""
        if not hasattr(self, '_source_ocr_texts') or not self._source_ocr_texts:
            self.log_error("没有原书文本可供匹配")
            return

        index_dir = os.path.join(project.project_dir, "index")

        with self.time_stage("执行文本匹配"):
            try:
                matcher = MultiStrategyMatcher(index_dir, use_simhash=True)
                match_manager = MatchResultManager(project.db_path)

                total_matches = 0
                high_conf = 0
                medium_conf = 0
                low_conf = 0

                for source_text in self._source_ocr_texts:
                    # 对每页文本进行匹配
                    text = source_text["text"]
                    page = source_text["page"]

                    # 滑动窗口匹配
                    window_size = 60
                    stride = 30

                    for i in range(0, max(1, len(text) - window_size + 1), stride):
                        query = text[i:i + window_size]
                        if len(query) < 20:  # 太短跳过
                            continue

                        results = matcher.match_text(query, top_k=3)

                        for r in results:
                            if r.confidence >= 0.35:  # 最低阈值
                                match_result = MatchResult(
                                    source_page=page,
                                    source_start=i,
                                    source_end=i + len(query),
                                    source_text=query,
                                    target_doc_id=r.target_pdf_id,
                                    target_page=r.target_page,
                                    target_text=r.target_text,
                                    confidence=r.confidence,
                                    match_type=r.match_type
                                )
                                match_manager.add_match(match_result)
                                total_matches += 1

                                if r.confidence >= 0.9:
                                    high_conf += 1
                                elif r.confidence >= 0.6:
                                    medium_conf += 1
                                else:
                                    low_conf += 1

                self.stats["match_stats"] = {
                    "total": total_matches,
                    "high_confidence": high_conf,
                    "medium_confidence": medium_conf,
                    "low_confidence": low_conf
                }
                self.log(f"  总匹配数: {total_matches}")
                self.log(f"  高置信度(>=90%): {high_conf}")
                self.log(f"  中置信度(60-90%): {medium_conf}")
                self.log(f"  低置信度(35-60%): {low_conf}")

            except Exception as e:
                self.log_error("匹配失败", e)

    def _generate_reports(self, project: Project):
        """生成报告"""
        os.makedirs(project.output_dir, exist_ok=True)

        with self.time_stage("生成HTML报告"):
            try:
                html_gen = HTMLReportGenerator(project)
                html_path = html_gen.generate()
                self.log(f"  HTML: {os.path.getsize(html_path)} bytes")
            except Exception as e:
                self.log_error("HTML报告生成失败", e)

        with self.time_stage("生成Excel报告"):
            try:
                excel_gen = ExcelReportGenerator(project)
                excel_path = excel_gen.generate()
                self.log(f"  Excel: {os.path.getsize(excel_path)} bytes")
            except Exception as e:
                self.log_error("Excel报告生成失败", e)

        with self.time_stage("生成Word报告"):
            try:
                word_gen = WordReportGenerator(project)
                word_path = word_gen.generate()
                self.log(f"  Word: {os.path.getsize(word_path)} bytes")
            except Exception as e:
                self.log_error("Word报告生成失败", e)

    def _print_summary(self):
        """打印汇总"""
        self.log("\n" + "=" * 60)
        self.log("测试汇总")
        self.log("=" * 60)

        # 各阶段耗时
        self.log("\n各阶段耗时:")
        total_time = 0
        for stage, elapsed in self.stats["stages"].items():
            self.log(f"  {stage}: {elapsed:.1f}秒")
            total_time += elapsed
        self.log(f"  总计: {total_time:.1f}秒 ({total_time/60:.1f}分钟)")

        # OCR统计
        self.log("\nOCR统计:")
        total_pages = 0
        total_chars = 0
        for pdf, stats in self.stats.get("ocr_stats", {}).items():
            self.log(f"  {pdf}: {stats['success']}/{stats['total']}页, {stats['chars']}字")
            total_pages += stats['success']
            total_chars += stats['chars']
        self.log(f"  合计: {total_pages}页, {total_chars}字")

        # 匹配统计
        match_stats = self.stats.get("match_stats", {})
        if match_stats:
            self.log("\n匹配统计:")
            self.log(f"  总匹配数: {match_stats.get('total', 0)}")
            self.log(f"  高置信度: {match_stats.get('high_confidence', 0)}")
            self.log(f"  中置信度: {match_stats.get('medium_confidence', 0)}")
            self.log(f"  低置信度: {match_stats.get('low_confidence', 0)}")

        # 错误和警告
        if self.stats["errors"]:
            self.log(f"\n错误数: {len(self.stats['errors'])}")
            for err in self.stats["errors"][:5]:
                self.log(f"  - {err['message']}")

        if self.stats["warnings"]:
            self.log(f"\n警告数: {len(self.stats['warnings'])}")

    def _save_stats(self):
        """保存统计数据"""
        stats_path = os.path.join(self.output_dir, "test_stats.json")
        with open(stats_path, "w", encoding="utf-8") as f:
            json.dump(self.stats, f, ensure_ascii=False, indent=2)
        self.log(f"\n统计数据已保存: {stats_path}")


if __name__ == "__main__":
    test_dir = "/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software/test"
    output_dir = "/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software/test_output"

    runner = TestRunner(test_dir, output_dir)
    runner.run()

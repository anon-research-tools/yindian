"""
OCR引擎测试
Tests for the OCR engine module
"""
import os
import pytest
import json
import tempfile
from dataclasses import asdict

from core.ocr_engine import OCREngine, OCRResult, OCRLine


class TestOCRLine:
    """测试OCRLine数据类"""

    def test_ocr_line_creation(self):
        """测试创建OCRLine"""
        line = OCRLine(
            index=0,
            text="测试文本",
            bbox=[10, 20, 100, 50],
            confidence=0.95
        )
        assert line.index == 0
        assert line.text == "测试文本"
        assert line.bbox == [10, 20, 100, 50]
        assert line.confidence == 0.95

    def test_ocr_line_to_dict(self):
        """测试OCRLine转换为字典"""
        line = OCRLine(
            index=0,
            text="测试",
            bbox=[0, 0, 10, 10],
            confidence=0.9
        )
        d = asdict(line)
        assert d["index"] == 0
        assert d["text"] == "测试"
        assert d["bbox"] == [0, 0, 10, 10]
        assert d["confidence"] == 0.9


class TestOCRResult:
    """测试OCRResult数据类"""

    def test_ocr_result_creation(self):
        """测试创建OCRResult"""
        result = OCRResult(
            page=1,
            success=True,
            text="测试文本",
            text_length=4,
            lines=[OCRLine(index=0, text="测试文本", bbox=[0, 0, 100, 20], confidence=0.95)]
        )
        assert result.page == 1
        assert result.success == True
        assert result.text == "测试文本"
        assert result.text_length == 4
        assert len(result.lines) == 1

    def test_ocr_result_default_source(self):
        """测试OCRResult默认source"""
        result = OCRResult(
            page=1,
            success=True,
            text="测试",
            text_length=2,
            lines=[]
        )
        assert result.source == "paddle_ocr"

    def test_ocr_result_custom_source(self):
        """测试OCRResult自定义source"""
        result = OCRResult(
            page=1,
            success=True,
            text="测试",
            text_length=2,
            lines=[],
            source="gemini"
        )
        assert result.source == "gemini"

    def test_ocr_result_to_dict(self):
        """测试OCRResult序列化"""
        result = OCRResult(
            page=1,
            success=True,
            text="测试文本",
            text_length=4,
            lines=[OCRLine(index=0, text="测试文本", bbox=[0, 0, 100, 20], confidence=0.95)],
            source="paddle_ocr",
            error=""
        )
        d = result.to_dict()

        assert d["page"] == 1
        assert d["success"] == True
        assert d["text_length"] == 4
        assert d["source"] == "paddle_ocr"
        assert d["error"] == ""
        assert len(d["lines"]) == 1
        assert d["lines"][0]["text"] == "测试文本"

    def test_ocr_result_from_dict(self):
        """测试OCRResult反序列化"""
        d = {
            "page": 1,
            "success": True,
            "text_length": 4,
            "source": "paddle_ocr",
            "error": "",
            "lines": [{"index": 0, "text": "测试", "bbox": [0, 0, 10, 10], "confidence": 0.9}]
        }
        result = OCRResult.from_dict(d)

        assert result.page == 1
        assert result.success == True
        assert result.text_length == 4
        assert result.source == "paddle_ocr"
        assert len(result.lines) == 1
        assert result.lines[0].text == "测试"

    def test_ocr_result_from_dict_empty_lines(self):
        """测试OCRResult反序列化空行"""
        d = {
            "page": 1,
            "success": False,
            "text_length": 0,
            "source": "paddle_ocr",
            "error": "No text detected"
        }
        result = OCRResult.from_dict(d)

        assert result.page == 1
        assert result.success == False
        assert len(result.lines) == 0
        assert result.error == "No text detected"

    def test_ocr_result_text_from_lines(self):
        """测试从行重建文本"""
        d = {
            "page": 1,
            "success": True,
            "text_length": 10,
            "source": "paddle_ocr",
            "error": "",
            "lines": [
                {"index": 0, "text": "第一行", "bbox": [0, 0, 10, 10], "confidence": 0.9},
                {"index": 1, "text": "第二行", "bbox": [0, 20, 10, 30], "confidence": 0.9}
            ]
        }
        result = OCRResult.from_dict(d)

        # 文本应该从行中重建
        assert "第一行" in result.text
        assert "第二行" in result.text

    def test_ocr_result_error_case(self):
        """测试错误情况"""
        result = OCRResult(
            page=1,
            success=False,
            text="",
            text_length=0,
            lines=[],
            error="OCR处理失败"
        )
        assert result.success == False
        assert result.error == "OCR处理失败"
        assert result.text == ""


class TestOCREngine:
    """测试OCREngine类"""

    def test_init_default_engine(self):
        """测试默认引擎初始化"""
        engine = OCREngine()
        assert engine.engine == "gemini"

    def test_init_paddle_engine(self):
        """测试PaddleOCR引擎初始化"""
        engine = OCREngine(engine="paddle")
        assert engine.engine == "paddle"

    def test_init_gemini_engine(self):
        """测试Gemini引擎初始化"""
        engine = OCREngine(engine="gemini", gemini_api_key="test_key")
        assert engine.engine == "gemini"
        assert engine.gemini_api_key == "test_key"

    def test_init_use_gpu_setting(self):
        """测试GPU设置"""
        engine = OCREngine(engine="paddle", use_gpu=True)
        assert engine.use_gpu == True

    def test_init_preprocess_enabled(self):
        """测试预处理启用"""
        engine = OCREngine(preprocess=True)
        assert engine.preprocess == True

    def test_init_preprocess_settings(self):
        """测试预处理详细设置"""
        engine = OCREngine(
            preprocess=True,
            preprocess_denoise=True,
            preprocess_binarize=False,
            preprocess_deskew=True
        )
        assert engine.preprocess == True

    def test_init_not_initialized(self):
        """测试初始化时OCR引擎未初始化"""
        engine = OCREngine()
        assert engine._initialized == False
        assert engine._ocr is None

    def test_count_cached_pages_empty_dir(self, temp_dir):
        """测试空目录中的缓存页数"""
        engine = OCREngine()
        count = engine.count_cached_pages(temp_dir)
        assert count == 0

    def test_count_cached_pages_with_files(self, temp_dir):
        """测试有缓存文件的目录"""
        engine = OCREngine()

        # 创建一些模拟缓存文件
        for i in range(3):
            with open(os.path.join(temp_dir, f"page_{i:04d}.txt"), 'w') as f:
                f.write("test")

        count = engine.count_cached_pages(temp_dir)
        assert count == 3

    def test_count_cached_pages_nonexistent_dir(self):
        """测试不存在的目录"""
        engine = OCREngine()
        count = engine.count_cached_pages("/nonexistent/path")
        assert count == 0

    def test_get_cached_result_not_found(self, temp_dir):
        """测试获取不存在的缓存结果"""
        engine = OCREngine()
        result = engine.get_cached_result(temp_dir, 1)
        assert result is None

    def test_get_cached_result_exists(self, temp_dir):
        """测试获取存在的缓存结果"""
        engine = OCREngine()

        # 创建缓存文件
        txt_path = os.path.join(temp_dir, "page_0001.txt")
        json_path = os.path.join(temp_dir, "page_0001.json")

        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write("测试文本")

        ocr_data = {
            "page": 1,
            "success": True,
            "text_length": 4,
            "source": "paddle_ocr",
            "error": "",
            "lines": [{"index": 0, "text": "测试文本", "bbox": [0, 0, 10, 10], "confidence": 0.9}]
        }
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(ocr_data, f)

        result = engine.get_cached_result(temp_dir, 1)
        assert result is not None
        assert result.page == 1
        assert result.text == "测试文本"


class TestOCREngineProcessImages:
    """测试OCR批量处理"""

    def test_process_images_creates_output_dir(self, temp_dir):
        """测试处理图像时创建输出目录"""
        engine = OCREngine()
        output_dir = os.path.join(temp_dir, "ocr_output")

        # 调用时不会实际处理（因为图像列表为空）
        results, new_count = engine.process_images([], output_dir)

        assert os.path.exists(output_dir)
        assert len(results) == 0
        assert new_count == 0

    def test_process_images_skip_existing(self, temp_dir):
        """测试跳过已存在的结果"""
        engine = OCREngine()
        output_dir = os.path.join(temp_dir, "ocr_output")
        os.makedirs(output_dir)

        # 创建已存在的缓存
        txt_path = os.path.join(output_dir, "page_0001.txt")
        json_path = os.path.join(output_dir, "page_0001.json")

        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write("缓存文本")

        ocr_data = {
            "page": 1,
            "success": True,
            "text_length": 4,
            "source": "paddle_ocr",
            "error": "",
            "lines": []
        }
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(ocr_data, f)

        # 处理时应该跳过已存在的
        image_paths = [(1, "/fake/path/image.png")]
        results, new_count = engine.process_images(
            image_paths, output_dir, skip_existing=True
        )

        assert len(results) == 1
        assert new_count == 0  # 没有新处理的
        assert results[0].text == "缓存文本"


class TestOCRResultSerialization:
    """测试OCR结果序列化和反序列化"""

    def test_roundtrip_serialization(self):
        """测试完整的序列化往返"""
        original = OCRResult(
            page=5,
            success=True,
            text="古籍测试文本内容",
            text_length=8,
            lines=[
                OCRLine(index=0, text="古籍测试", bbox=[10, 20, 100, 50], confidence=0.92),
                OCRLine(index=1, text="文本内容", bbox=[10, 60, 100, 90], confidence=0.88)
            ],
            source="gemini",
            error=""
        )

        # 序列化
        d = original.to_dict()

        # 反序列化
        restored = OCRResult.from_dict(d)

        assert restored.page == original.page
        assert restored.success == original.success
        assert restored.text_length == original.text_length
        assert restored.source == original.source
        assert len(restored.lines) == len(original.lines)
        assert restored.lines[0].text == original.lines[0].text
        assert restored.lines[0].confidence == original.lines[0].confidence

    def test_json_serialization(self):
        """测试JSON序列化"""
        result = OCRResult(
            page=1,
            success=True,
            text="测试",
            text_length=2,
            lines=[OCRLine(index=0, text="测试", bbox=[0, 0, 10, 10], confidence=0.9)],
            source="paddle_ocr",
            error=""
        )

        # 转换为JSON字符串
        json_str = json.dumps(result.to_dict(), ensure_ascii=False)

        # 从JSON恢复
        d = json.loads(json_str)
        restored = OCRResult.from_dict(d)

        assert restored.text == "测试"
        assert restored.page == 1

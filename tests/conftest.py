"""
共享测试 fixtures
Shared test fixtures for the Yindian test suite
"""
import os
import sys
import pytest
import tempfile
import shutil
import sqlite3

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture
def temp_dir():
    """创建临时目录"""
    d = tempfile.mkdtemp()
    yield d
    shutil.rmtree(d, ignore_errors=True)


@pytest.fixture
def temp_db_path(temp_dir):
    """创建临时数据库路径"""
    return os.path.join(temp_dir, "test.db")


@pytest.fixture
def sample_text():
    """示例古籍文本"""
    return "子曰學而時習之不亦說乎有朋自遠方來不亦樂乎"


@pytest.fixture
def sample_text_with_punctuation():
    """带标点的示例古籍文本"""
    return "子曰：「學而時習之，不亦說乎？有朋自遠方來，不亦樂乎？」"


@pytest.fixture
def sample_ocr_text():
    """模拟OCR识别的文本"""
    return """紅雨樓集不分卷明徐勃撰
萬曆三十九年序刻本
前歲法海寺中秋月夜
與諸友人共賞明月"""


@pytest.fixture
def sample_docs():
    """示例文档列表"""
    return [
        {"pdf_id": 1, "page": 1, "text": "紅雨樓集不分卷明徐勃撰"},
        {"pdf_id": 1, "page": 2, "text": "萬曆三十九年序刻本"},
        {"pdf_id": 2, "page": 1, "text": "前歲法海寺中秋月夜"},
        {"pdf_id": 2, "page": 2, "text": "與諸友人共賞明月飲酒賦詩"},
    ]


@pytest.fixture
def longer_sample_docs():
    """更长的示例文档列表（用于SimHash测试）"""
    return [
        {"pdf_id": 1, "page": 1, "text": "紅雨樓集不分卷明徐勃撰稀見古籍文獻叢刊"},
        {"pdf_id": 1, "page": 2, "text": "萬曆三十九年序刻本藏於上海圖書館珍本室"},
        {"pdf_id": 2, "page": 1, "text": "前歲法海寺中秋月夜與諸友人共賞明月飲酒賦詩"},
        {"pdf_id": 2, "page": 2, "text": "今夜復來此地懷念往昔情景不勝感慨萬千"},
    ]


@pytest.fixture
def sample_pdf_path():
    """返回测试PDF路径（如果存在）"""
    test_pdf = os.path.join(os.path.dirname(__file__), "fixtures", "test.pdf")
    if os.path.exists(test_pdf):
        return test_pdf
    return None


@pytest.fixture
def mock_project_dir(temp_dir):
    """创建模拟项目目录结构"""
    project_dir = os.path.join(temp_dir, "test_project")
    os.makedirs(project_dir)
    os.makedirs(os.path.join(project_dir, "images"))
    os.makedirs(os.path.join(project_dir, "ocr"))
    os.makedirs(os.path.join(project_dir, "index"))
    os.makedirs(os.path.join(project_dir, "output"))
    return project_dir


@pytest.fixture
def initialized_project_db(mock_project_dir):
    """创建已初始化的项目数据库"""
    db_path = os.path.join(mock_project_dir, "project.db")

    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()

        # 项目表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS project (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'new',
                total_pages INTEGER DEFAULT 0,
                processed_pages INTEGER DEFAULT 0,
                current_step TEXT,
                window_size INTEGER DEFAULT 60,
                stride INTEGER DEFAULT 30,
                min_overlap INTEGER DEFAULT 6,
                whoosh_weight REAL DEFAULT 0.6,
                simhash_weight REAL DEFAULT 0.4,
                high_threshold REAL DEFAULT 0.9,
                medium_threshold REAL DEFAULT 0.6,
                low_threshold REAL DEFAULT 0.35,
                total_matches INTEGER DEFAULT 0,
                high_confidence_count INTEGER DEFAULT 0,
                medium_confidence_count INTEGER DEFAULT 0,
                low_confidence_count INTEGER DEFAULT 0
            )
        """)

        # 文档表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL,
                name TEXT NOT NULL,
                path TEXT NOT NULL,
                file_hash TEXT,
                page_count INTEGER DEFAULT 0,
                status TEXT DEFAULT 'pending',
                added_at TEXT NOT NULL,
                processed_at TEXT
            )
        """)

        # 匹配结果表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS matches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_doc_id INTEGER NOT NULL,
                source_page INTEGER NOT NULL,
                source_start INTEGER,
                source_end INTEGER,
                source_text TEXT NOT NULL,
                target_doc_id INTEGER NOT NULL,
                target_page INTEGER NOT NULL,
                target_text TEXT NOT NULL,
                confidence REAL NOT NULL,
                match_type TEXT,
                scores_json TEXT,
                created_at TEXT NOT NULL
            )
        """)

        conn.commit()

    return db_path


@pytest.fixture
def sample_match_data():
    """示例匹配结果数据"""
    return {
        "source_doc_id": 1,
        "source_page": 1,
        "source_start": 0,
        "source_end": 20,
        "source_text": "子曰學而時習之不亦說乎",
        "target_doc_id": 2,
        "target_page": 5,
        "target_text": "子曰學而時習之不亦說乎有朋自遠方來",
        "confidence": 0.85,
        "match_type": "whoosh",
        "scores": {"whoosh": 0.85, "simhash": 0.0}
    }


@pytest.fixture
def sample_ocr_lines():
    """示例OCR行数据"""
    return [
        {"index": 0, "text": "紅雨樓集不分卷", "bbox": [10, 10, 200, 50], "confidence": 0.95},
        {"index": 1, "text": "明徐勃撰", "bbox": [10, 60, 150, 100], "confidence": 0.92},
        {"index": 2, "text": "萬曆三十九年序刻本", "bbox": [10, 110, 250, 150], "confidence": 0.88},
    ]


# 跳过条件
def pytest_configure(config):
    """配置pytest标记"""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "requires_pdf: marks tests that require a real PDF file"
    )
    config.addinivalue_line(
        "markers", "requires_ocr: marks tests that require OCR engine"
    )

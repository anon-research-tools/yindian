"""
引典 - 核心处理引擎模块

注意: ProcessingPipeline 和 BatchProcessor 需要单独导入，以避免循环引用:
    from core.pipeline import ProcessingPipeline
    from core.batch_processor import BatchProcessor
"""
from .logging_config import setup_logging, get_logger, init_default_logging
from .normalizer import TextNormalizer, VariantNormalizer, normalize_text
from .pdf_extractor import PDFExtractor
from .ocr_engine import OCREngine
from .image_preprocessor import ImagePreprocessor, preprocess_image, CV2_AVAILABLE
from .whoosh_index import WhooshIndex
from .simhash_index import SimHashIndex
from .matcher import MultiStrategyMatcher, MatchResult as MatcherResult
# 注意: pipeline 和 batch_processor 不在此导入，避免循环依赖
# from .pipeline import ProcessingPipeline
# from .batch_processor import BatchProcessor, BatchItem, BatchItemStatus, BatchProcessorBuilder
from .error_messages import (
    translate_error,
    get_error_message,
    get_error_suggestion,
    YindianError,
    PDFError,
    OCRError,
    IndexBuildError,
    MatchError,
    ConfigError,
    NetworkError,
)
from .version import (
    __version__,
    VERSION,
    VERSION_INFO,
    get_version,
    get_version_tuple,
    compare_versions,
)
from .update_checker import (
    UpdateInfo,
    check_for_updates,
    check_for_updates_async,
    get_github_releases_url,
)

__all__ = [
    # Logging (imported first to avoid circular dependency)
    "setup_logging",
    "get_logger",
    "init_default_logging",
    # Text processing
    "TextNormalizer",
    "VariantNormalizer",
    "normalize_text",
    "PDFExtractor",
    "OCREngine",
    "ImagePreprocessor",
    "preprocess_image",
    "CV2_AVAILABLE",
    "WhooshIndex",
    "SimHashIndex",
    "MultiStrategyMatcher",
    "MatcherResult",
    # Note: ProcessingPipeline and BatchProcessor need separate import:
    #   from core.pipeline import ProcessingPipeline
    #   from core.batch_processor import BatchProcessor
    # Error handling
    "translate_error",
    "get_error_message",
    "get_error_suggestion",
    "YindianError",
    "PDFError",
    "OCRError",
    "IndexBuildError",
    "MatchError",
    "ConfigError",
    "NetworkError",
    # Version
    "__version__",
    "VERSION",
    "VERSION_INFO",
    "get_version",
    "get_version_tuple",
    "compare_versions",
    # Update checker
    "UpdateInfo",
    "check_for_updates",
    "check_for_updates_async",
    "get_github_releases_url",
]

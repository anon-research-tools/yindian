"""
引典 v2.0 - 界面文字集中管理
UI Strings Manager

使用说明:
1. 所有界面文字都定义在这里
2. 支持中英文切换 (通过设置 locale)
3. 修改文字只需改这里，无需改动其他文件

Usage:
    from ui.strings import get_string, get_string as _
    
    # 获取当前语言的文字
    title = get_string('app_title')
    
    # 或者使用简写
    title = _('app_title')
    
    # 带变量的文字
    msg = get_string('files_added', count=5)
"""
from typing import Dict, Optional


# ============ 默认语言配置 ============
DEFAULT_LOCALE = 'zh'  # 可选: 'zh' (中文), 'en' (英文)


# ============ 所有界面文字定义 ============
STRINGS: Dict[str, Dict[str, str]] = {
    # ==================== 通用 ====================
    'app_name': {
        'zh': '引典',
        'en': 'YinDian',
    },
    'app_full_name': {
        'zh': '引典 - 引文智能匹配系统',
        'en': 'YinDian -Text Citation Matching System v2',
    },
    'confirm': {
        'zh': '确认',
        'en': 'Confirm',
    },
    'cancel': {
        'zh': '取消',
        'en': 'Cancel',
    },
    'save': {
        'zh': '保存',
        'en': 'Save',
    },
    'close': {
        'zh': '关闭',
        'en': 'Close',
    },
    'delete': {
        'zh': '删除',
        'en': 'Delete',
    },
    'edit': {
        'zh': '编辑',
        'en': 'Edit',
    },
    'back': {
        'zh': '返回',
        'en': 'Back',
    },
    'loading': {
        'zh': '加载中...',
        'en': 'Loading...',
    },
    'processing': {
        'zh': '处理中...',
        'en': 'Processing...',
    },
    'success': {
        'zh': '成功',
        'en': 'Success',
    },
    'error': {
        'zh': '错误',
        'en': 'Error',
    },
    'warning': {
        'zh': '警告',
        'en': 'Warning',
    },
    'info': {
        'zh': '提示',
        'en': 'Info',
    },
    
    # ==================== 主窗口 - 标题区域 ====================
    'main_title': {
        'zh': '引典 · 引文智能匹配',
        'en': 'Intelligent Citation Matching',
    },
    'main_subtitle': {
        'zh': '上传文献，智能匹配古籍引文',
        'en': 'Upload documents, intelligently match ancient citations',
    },
    
    # ==================== 主窗口 - 上传卡片 ====================
    # 原典文献卡片 (Source)
    'source_card_title_en': {
        'zh': '',
        'en': '',
    },
    'source_card_title_cn': {
        'zh': '原典文献',
        'en': 'Source Documents',
    },
    'source_card_subtitle': {
        'zh': '',
        'en': 'Original Ancient Texts',
    },
    'source_card_footer': {
        'zh': 'SOURCE DOCUMENTS',
        'en': 'SOURCE DOCUMENTS',
    },
    
    # 古籍典藏卡片 (Target)
    'target_card_title_en': {
        'zh': '',
        'en': '',
    },
    'target_card_title_cn': {
        'zh': '古籍典藏',
        'en': 'Reference Library',
    },
    'target_card_subtitle': {
        'zh': '',
        'en': '',
    },
    'target_card_footer': {
        'zh': 'REFERENCE LIBRARY',
        'en': 'REFERENCE LIBRARY',
    },
    
    # 拖放区域
    'drop_hint_main': {
        'zh': '拖放 PDF 文件到此处',
        'en': 'Drop PDF files here',
    },
    'drop_hint_sub': {
        'zh': '或点击选择文件',
        'en': 'or click to select',
    },
    'drop_hint_dragover': {
        'zh': '释放以上传文件',
        'en': 'Release to upload',
    },
    'files_added_count': {
        'zh': '已添加 {count} 个文件',
        'en': '{count} files added',
    },
    'file_count_label': {
        'zh': '{count} files',
        'en': '{count} files',
    },
    
    # ==================== 主窗口 - 按钮 ====================
    'btn_start_matching': {
        'zh': '▶  开始智能匹配',
        'en': '▶  Start Matching',
    },
    'btn_stop_processing': {
        'zh': '停止处理',
        'en': 'Stop Processing',
    },
    'btn_open_report': {
        'zh': '打开报告',
        'en': 'Open Report',
    },
    'btn_export': {
        'zh': '导出',
        'en': 'Export',
    },
    'btn_new_project': {
        'zh': '新建项目',
        'en': 'New Project',
    },
    'btn_settings': {
        'zh': '设置',
        'en': 'Settings',
    },
    
    # ==================== 主窗口 - 状态提示 ====================
    'status_ready': {
        'zh': '支持批量上传 · 自动 OCR 识别 · 智能引文匹配',
        'en': 'Batch upload · Auto OCR · Smart matching',
    },
    'status_processing': {
        'zh': '正在处理...',
        'en': 'Processing...',
    },
    'status_completed': {
        'zh': '✓ 处理完成！发现 {count} 个匹配',
        'en': '✓ Completed! Found {count} matches',
    },
    'status_error': {
        'zh': '✗ {message}',
        'en': '✗ {message}',
    },
    'status_switch_project': {
        'zh': '已切换到项目: {name}',
        'en': 'Switched to project: {name}',
    },
    
    # ==================== 主窗口 - 版权信息 ====================
    'copyright': {
        'zh': '引典 — 数字文献学核心工具 · Developed by 李周渊',
        'en': 'YinDian — Digital Philology Tool · Developed by Li Zhouyuan',
    },
    
    # ==================== 导航栏 ====================
    'nav_home': {
        'zh': '主页',
        'en': 'Home',
    },
    'nav_history': {
        'zh': '处理历史',
        'en': 'History',
    },
    'nav_settings': {
        'zh': '设置',
        'en': 'Settings',
    },
    'nav_help': {
        'zh': '帮助',
        'en': 'Help',
    },
    'nav_home_tooltip': {
        'zh': '主页 - 上传和处理文档',
        'en': 'Home - Upload and process documents',
    },
    'nav_history_tooltip': {
        'zh': '处理历史 (Ctrl+H) - 查看所有项目和记录',
        'en': 'History (Ctrl+H) - View all projects and records',
    },
    'nav_settings_tooltip': {
        'zh': '设置 (Ctrl+,) - 配置OCR引擎和参数',
        'en': 'Settings (Ctrl+,) - Configure OCR engine and parameters',
    },
    
    # ==================== 设置对话框 - 标签页 ====================
    'tab_ocr_engine': {
        'zh': 'OCR 引擎',
        'en': 'OCR Engine',
    },
    'tab_matching': {
        'zh': '匹配参数',
        'en': 'Matching',
    },
    'tab_performance': {
        'zh': '性能优化',
        'en': 'Performance',
    },
    'tab_export': {
        'zh': '导出设置',
        'en': 'Export',
    },
    
    # ==================== 设置对话框 - OCR引擎 ====================
    'ocr_group_title': {
        'zh': '选择 OCR 引擎',
        'en': 'Select OCR Engine',
    },
    'ocr_paddle_label': {
        'zh': 'PaddleOCR',
        'en': 'PaddleOCR',
    },
    'ocr_paddle_desc': {
        'zh': '推荐 · 离线使用 · 无需 API Key',
        'en': 'Recommended · Offline · No API Key needed',
    },
    'ocr_gemini_label': {
        'zh': 'Gemini API',
        'en': 'Gemini API',
    },
    'ocr_gemini_desc': {
        'zh': '高级 · 在线使用 · 需要 API Key',
        'en': 'Advanced · Online · Requires API Key',
    },
    'api_key_label': {
        'zh': 'API Key',
        'en': 'API Key',
    },
    'api_key_placeholder': {
        'zh': '填入你的Gemini API密钥',
        'en': 'Enter your Gemini API key',
    },
    'api_key_get_link': {
        'zh': '点击获取免费API密钥',
        'en': 'Get free API key',
    },
    'api_key_show': {
        'zh': '显示密钥',
        'en': 'Show',
    },
    'api_key_hide': {
        'zh': '隐藏密钥',
        'en': 'Hide',
    },
    'api_key_copy': {
        'zh': '复制',
        'en': 'Copy',
    },
    'api_key_copied': {
        'zh': '已复制',
        'en': 'Copied',
    },
    'api_key_test': {
        'zh': '测试连接',
        'en': 'Test',
    },
    'api_test_testing': {
        'zh': '正在测试连接...',
        'en': 'Testing connection...',
    },
    'api_test_success': {
        'zh': '✓ 连接成功！找到 {count} 个可用模型',
        'en': '✓ Connected! Found {count} available models',
    },
    'api_test_failed': {
        'zh': '✗ 连接失败: {message}',
        'en': '✗ Connection failed: {message}',
    },
    
    # ==================== 设置对话框 - 匹配参数 ====================
    'threshold_group_title': {
        'zh': '匹配阈值',
        'en': 'Matching Thresholds',
    },
    'threshold_high_label': {
        'zh': '高置信度阈值:',
        'en': 'High Threshold:',
    },
    'threshold_medium_label': {
        'zh': '中置信度阈值:',
        'en': 'Medium Threshold:',
    },
    'threshold_low_label': {
        'zh': '低置信度阈值:',
        'en': 'Low Threshold:',
    },
    'threshold_high_tooltip': {
        'zh': '高置信度阈值: 控制严格匹配的标准\n· 0.90+: 非常严格\n· 0.80-0.90: 严格\n· 0.70-0.80: 适中',
        'en': 'High threshold: Controls strict matching\n· 0.90+: Very strict\n· 0.80-0.90: Strict\n· 0.70-0.80: Moderate',
    },
    'threshold_medium_tooltip': {
        'zh': '中置信度阈值: 控制中等匹配的标准\n· 0.70+: 较严格\n· 0.50-0.70: 适中\n· 0.40-0.50: 宽松',
        'en': 'Medium threshold: Controls medium matching\n· 0.70+: Strict\n· 0.50-0.70: Moderate\n· 0.40-0.50: Loose',
    },
    'threshold_low_tooltip': {
        'zh': '低置信度阈值: 控制潜在匹配的最低标准\n· 0.40+: 过滤低置信度\n· 0.30-0.40: 推荐设置\n· 0.20-0.30: 非常宽松',
        'en': 'Low threshold: Controls minimum matching\n· 0.40+: Filter low confidence\n· 0.30-0.40: Recommended\n· 0.20-0.30: Very loose',
    },
    'threshold_warning_invalid': {
        'zh': '⚠️ 警告：阈值必须满足 高 > 中 > 低',
        'en': '⚠️ Warning: Must satisfy High > Medium > Low',
    },
    'threshold_hint': {
        'zh': '阈值越高，匹配越严格；需满足：高 > 中 > 低',
        'en': 'Higher threshold = stricter matching; Must be: High > Medium > Low',
    },
    
    # ==================== 设置对话框 - 性能优化 ====================
    'performance_group_title': {
        'zh': 'OCR性能设置',
        'en': 'OCR Performance',
    },
    'parallel_workers_label': {
        'zh': 'OCR并行进程数:',
        'en': 'OCR Workers:',
    },
    'parallel_workers_tooltip': {
        'zh': '更多进程 = 更快速度，但需要更多内存\n每进程约需500MB内存\n建议设置为CPU核心数的一半',
        'en': 'More workers = faster speed, but more memory\n~500MB per worker\nRecommend: half of CPU cores',
    },
    'parallel_workers_desc': {
        'zh': '当前CPU核心数: {cores}，建议使用 {recommend} 个进程',
        'en': 'CPU cores: {cores}, Recommend: {recommend} workers',
    },
    'preprocess_group_title': {
        'zh': '图像预处理',
        'en': 'Image Preprocessing',
    },
    'preprocess_enable': {
        'zh': '启用图像预处理（提升OCR识别质量）',
        'en': 'Enable preprocessing (improves OCR quality)',
    },
    'preprocess_enable_tooltip': {
        'zh': '对图像进行预处理可以提升古籍OCR的识别准确率\n需要安装 opencv-python 库',
        'en': 'Preprocessing improves ancient text OCR accuracy\nRequires opencv-python',
    },
    'preprocess_denoise': {
        'zh': '去噪处理',
        'en': 'Denoising',
    },
    'preprocess_denoise_tooltip': {
        'zh': '去除图像中的噪点，提升文字清晰度',
        'en': 'Remove noise to improve text clarity',
    },
    'preprocess_binarize': {
        'zh': '自适应二值化',
        'en': 'Adaptive Binarization',
    },
    'preprocess_binarize_tooltip': {
        'zh': '将图像转换为黑白，增强文字与背景对比度',
        'en': 'Convert to black & white, enhance contrast',
    },
    'preprocess_deskew': {
        'zh': '倾斜校正',
        'en': 'Deskew',
    },
    'preprocess_deskew_tooltip': {
        'zh': '自动检测并校正图像倾斜角度',
        'en': 'Auto-detect and correct image skew',
    },
    'preprocess_warning': {
        'zh': '注意：预处理会增加OCR处理时间',
        'en': 'Note: Preprocessing increases OCR time',
    },
    
    # ==================== 设置对话框 - 导出设置 ====================
    'export_group_title': {
        'zh': '导出设置',
        'en': 'Export Settings',
    },
    'export_format_label': {
        'zh': '默认导出格式:',
        'en': 'Default Export Format:',
    },
    'export_format_html': {
        'zh': 'HTML 报告',
        'en': 'HTML Report',
    },
    'export_format_excel': {
        'zh': 'Excel 报告',
        'en': 'Excel Report',
    },
    'export_format_word': {
        'zh': 'Word 报告',
        'en': 'Word Report',
    },
    'export_format_tooltip': {
        'zh': '处理完成后自动导出的报告格式',
        'en': 'Auto-export format after processing',
    },
    'export_format_desc': {
        'zh': '处理完成后将自动导出为选定格式的报告',
        'en': 'Will auto-export to selected format after processing',
    },
    
    # ==================== 设置对话框 - 外观 ====================
    'appearance_group_title': {
        'zh': '外观设置',
        'en': 'Appearance',
    },
    'dark_mode': {
        'zh': '深色模式',
        'en': 'Dark Mode',
    },
    'dark_mode_tooltip': {
        'zh': '启用深色主题以减少眼睛疲劳',
        'en': 'Enable dark theme to reduce eye strain',
    },
    'dark_mode_desc': {
        'zh': '切换应用程序的颜色主题',
        'en': 'Toggle application color theme',
    },
    
    # ==================== 设置对话框 - 错误提示 ====================
    'error_api_key_required': {
        'zh': '使用Gemini需要填入API密钥。\n如果没有密钥，请选择PaddleOCR。',
        'en': 'Gemini requires an API key.\nSelect PaddleOCR if you don\'t have one.',
    },
    'error_threshold_invalid': {
        'zh': '匹配阈值设置无效。\n请确保：高置信度 > 中置信度 > 低置信度',
        'en': 'Invalid threshold settings.\nMust be: High > Medium > Low',
    },
    'error_gemini_dependency': {
        'zh': 'Gemini OCR 需要 google-genai 库。\n\n请在终端运行以下命令安装：\npip install google-genai\n\n安装完成后重新选择 Gemini 引擎。',
        'en': 'Gemini OCR requires google-genai library.\n\nInstall with:\npip install google-genai\n\nThen reselect Gemini engine.',
    },
    
    # ==================== 历史页面 ====================
    'history_title': {
        'zh': '处理历史',
        'en': 'Processing History',
    },
    'history_empty': {
        'zh': '暂无处理记录',
        'en': 'No processing records',
    },
    'history_project_name': {
        'zh': '项目名称',
        'en': 'Project Name',
    },
    'history_created_time': {
        'zh': '创建时间',
        'en': 'Created',
    },
    'history_status': {
        'zh': '状态',
        'en': 'Status',
    },
    'history_actions': {
        'zh': '操作',
        'en': 'Actions',
    },
    'history_status_completed': {
        'zh': '已完成',
        'en': 'Completed',
    },
    'history_status_processing': {
        'zh': '处理中',
        'en': 'Processing',
    },
    'history_status_failed': {
        'zh': '失败',
        'en': 'Failed',
    },
    'history_btn_view': {
        'zh': '查看',
        'en': 'View',
    },
    'history_btn_report': {
        'zh': '报告',
        'en': 'Report',
    },
    'history_btn_delete': {
        'zh': '删除',
        'en': 'Delete',
    },
    
    # ==================== 对话框 - 确认提示 ====================
    'dialog_confirm_switch_project_title': {
        'zh': '切换项目',
        'en': 'Switch Project',
    },
    'dialog_confirm_switch_project_msg': {
        'zh': '是否切换到项目「{name}」？\n\n当前未保存的工作将会丢失。',
        'en': 'Switch to project "{name}"?\n\nUnsaved work will be lost.',
    },
    'dialog_confirm_start_title': {
        'zh': '确认开始',
        'en': 'Confirm Start',
    },
    'dialog_confirm_start_msg': {
        'zh': '即将处理 {total} 个文件\n\n原书: {source} 个\n古籍库: {target} 个\n\n处理过程可能需要较长时间，是否继续？',
        'en': 'About to process {total} files\n\nSource: {source}\nLibrary: {target}\n\nThis may take a while. Continue?',
    },
    'dialog_confirm_stop_title': {
        'zh': '确认停止',
        'en': 'Confirm Stop',
    },
    'dialog_confirm_stop_msg': {
        'zh': '确定要停止处理吗？\n已完成的部分将被保留。',
        'en': 'Stop processing?\nCompleted work will be preserved.',
    },
    'dialog_confirm_quit_title': {
        'zh': '确认退出',
        'en': 'Confirm Exit',
    },
    'dialog_confirm_quit_msg': {
        'zh': '正在处理中，确定要退出吗？\n处理将被中断。',
        'en': 'Processing in progress. Exit now?\nCurrent work will be interrupted.',
    },
    'dialog_report_not_found_title': {
        'zh': '报告不存在',
        'en': 'Report Not Found',
    },
    'dialog_report_not_found_msg': {
        'zh': '项目「{name}」的报告不存在。\n\n请确保项目已成功完成处理。',
        'en': 'Report for project "{name}" not found.\n\nEnsure the project was completed successfully.',
    },
    'dialog_complete_title': {
        'zh': '处理完成',
        'en': 'Processing Complete',
    },
    'dialog_complete_msg': {
        'zh': '处理完成！发现 {count} 个匹配结果\n\n是否打开HTML报告？',
        'en': 'Completed! Found {count} matches.\n\nOpen HTML report?',
    },
    
    # ==================== Toast 通知 ====================
    'toast_file_added': {
        'zh': '已添加 {count} 个{type}文件',
        'en': 'Added {count} {type} file(s)',
    },
    'toast_file_add_error': {
        'zh': '添加文件失败: {message}',
        'en': 'Failed to add file: {message}',
    },
    'toast_project_created': {
        'zh': '已创建新项目: {name}',
        'en': 'Created new project: {name}',
    },
    'toast_project_create_error': {
        'zh': '创建项目失败: {message}',
        'en': 'Failed to create project: {message}',
    },
    'toast_project_switched': {
        'zh': '已切换到项目: {name}',
        'en': 'Switched to project: {name}',
    },
    'toast_help_opened': {
        'zh': '已打开帮助文档',
        'en': 'Help documentation opened',
    },
    'toast_help_open_error': {
        'zh': '无法打开帮助文档: {message}',
        'en': 'Cannot open help: {message}',
    },
    'toast_report_open_error': {
        'zh': '无法打开报告: {message}',
        'en': 'Cannot open report: {message}',
    },
    'toast_processing_started': {
        'zh': '开始处理...',
        'en': 'Processing started...',
    },
    'toast_processing_stopped': {
        'zh': '处理已停止',
        'en': 'Processing stopped',
    },
    'toast_processing_complete': {
        'zh': '处理完成！',
        'en': 'Processing complete!',
    },
    'toast_no_matches': {
        'zh': '处理完成！没有发现匹配结果',
        'en': 'Complete! No matches found',
    },
    'toast_error': {
        'zh': '错误: {message}',
        'en': 'Error: {message}',
    },
    'toast_warning_no_source': {
        'zh': '请先添加原书 PDF 文件',
        'en': 'Please add source PDF files first',
    },
    'toast_warning_no_target': {
        'zh': '请先添加古籍库 PDF 文件',
        'en': 'Please add library PDF files first',
    },
    'toast_warning_partial_error': {
        'zh': '部分文件添加失败:\n{message}',
        'en': 'Some files failed to add:\n{message}',
    },
    'toast_settings_saved': {
        'zh': '设置已保存',
        'en': 'Settings saved',
    },
}


# ============ 语言管理类 ============
class LocaleManager:
    """语言管理器 - 单例模式"""
    
    _instance = None
    _current_locale = DEFAULT_LOCALE
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def set_locale(self, locale: str):
        """设置当前语言"""
        if locale in ('zh', 'en'):
            self._current_locale = locale
    
    def get_locale(self) -> str:
        """获取当前语言"""
        return self._current_locale


# 全局语言管理器实例
_locale_manager = LocaleManager()


def set_locale(locale: str):
    """
    设置界面语言
    
    Args:
        locale: 'zh' (中文) 或 'en' (英文)
    
    Example:
        set_locale('en')  # 切换到英文
        set_locale('zh')  # 切换到中文
    """
    _locale_manager.set_locale(locale)


def get_locale() -> str:
    """获取当前语言设置"""
    return _locale_manager.get_locale()


def get_string(key: str, **kwargs) -> str:
    """
    获取指定 key 的文字内容
    
    Args:
        key: 文字 key
        **kwargs: 用于替换的变量，如 {name}, {count}
    
    Returns:
        对应语言的文字字符串
    
    Example:
        >>> get_string('app_title')
        '引典'
        
        >>> get_string('files_added_count', count=5)
        '已添加 5 个文件'
        
        >>> get_string('dialog_confirm_start_msg', total=10, source=3, target=7)
        '即将处理 10 个文件\n\n原书: 3 个\n古籍库: 7 个\n\n处理过程可能需要较长时间，是否继续？'
    """
    locale = _locale_manager.get_locale()
    
    # 获取对应语言的字符串
    if key in STRINGS:
        text = STRINGS[key].get(locale, STRINGS[key].get('zh', key))
    else:
        # 如果 key 不存在，返回 key 本身（方便调试）
        text = key
    
    # 替换变量
    if kwargs:
        try:
            text = text.format(**kwargs)
        except KeyError as e:
            logger = get_logger("strings")
            logger.warning(f"String '{key}' missing variable: {e}")
    
    return text


# 简写别名，方便使用
_ = get_string


def list_all_keys() -> list:
    """列出所有可用的文字 key（调试用）"""
    return sorted(STRINGS.keys())


def search_keys(query: str) -> list:
    """搜索包含指定关键词的 key"""
    return [k for k in STRINGS.keys() if query.lower() in k.lower()]


# 向后兼容的快捷函数
def get_str(key: str, **kwargs) -> str:
    """get_string 的别名"""
    return get_string(key, **kwargs)

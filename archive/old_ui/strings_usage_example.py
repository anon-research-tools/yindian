"""
引典 v2.0 - 界面文字使用示例
演示如何在项目中使用 ui/strings.py 管理界面文字
"""

# ============ 导入字符串管理器 ============
from ui.strings import get_string, get_string as _, set_locale, get_locale, list_all_keys, search_keys


# ============ 示例 1: 基础使用 ============
def example_basic_usage():
    """基础使用示例"""
    
    # 方式 1: 使用完整函数名
    title = get_string('app_title')
    print(f"App Title: {title}")
    
    # 方式 2: 使用简写 _ (推荐)
    subtitle = _('main_subtitle')
    print(f"Subtitle: {subtitle}")
    
    # 方式 3: 带变量的文字
    status = get_string('status_completed', count=42)
    print(f"Status: {status}")
    
    # 方式 4: 多个变量
    message = get_string(
        'dialog_confirm_start_msg',
        total=10,
        source=3,
        target=7
    )
    print(f"Message: {message}")


# ============ 示例 2: 语言切换 ============
def example_language_switch():
    """语言切换示例"""
    
    print("\n=== 语言切换示例 ===")
    
    # 默认是中文
    print(f"当前语言: {get_locale()}")
    print(f"标题: {_('app_title')}")
    print(f"按钮: {_('btn_start_matching')}")
    
    # 切换到英文
    set_locale('en')
    print(f"\n切换到: {get_locale()}")
    print(f"Title: {_('app_title')}")
    print(f"Button: {_('btn_start_matching')}")
    
    # 切回中文
    set_locale('zh')
    print(f"\n切回: {get_locale()}")
    print(f"标题: {_('app_title')}")


# ============ 示例 3: 在实际 UI 中使用 ============
def example_in_ui():
    """
    在实际 PyQt UI 中的使用示例
    """
    from PyQt6.QtWidgets import QLabel, QPushButton, QGroupBox
    
    # 创建标签
    title_label = QLabel(_('main_title'))
    subtitle_label = QLabel(_('main_subtitle'))
    
    # 创建按钮
    start_btn = QPushButton(_('btn_start_matching'))
    stop_btn = QPushButton(_('btn_stop_processing'))
    
    # 创建分组框
    ocr_group = QGroupBox(_('ocr_group_title'))
    
    # 带变量的提示
    file_count = 5
    status_label = QLabel(_('files_added_count', count=file_count))
    # 结果: "已添加 5 个文件"


# ============ 示例 4: 调试和查找 ============
def example_debug():
    """调试和查找示例"""
    
    print("\n=== 调试功能 ===")
    
    # 列出所有 key (用于查看有哪些可用)
    all_keys = list_all_keys()
    print(f"总共有 {len(all_keys)} 个文字定义")
    print(f"前 10 个: {all_keys[:10]}")
    
    # 搜索包含特定关键词的 key
    matching_keys = search_keys('error')
    print(f"\n包含 'error' 的 key: {matching_keys}")
    
    # 搜索 toast 相关的
    toast_keys = search_keys('toast')
    print(f"\nToast 相关的 key: {toast_keys}")


# ============ 示例 5: 新增自定义文字 ============
def example_add_custom_strings():
    """
    如何在运行时添加自定义文字（不推荐，建议直接修改 strings.py）
    """
    from ui.strings import STRINGS
    
    # 添加新的文字定义
    STRINGS['my_custom_text'] = {
        'zh': '这是自定义文字',
        'en': 'This is custom text',
    }
    
    # 使用新添加的文字
    print(_('my_custom_text'))


# ============ 示例 6: 完整的主窗口文字配置 ============
def example_full_main_window():
    """
    完整的主窗口文字配置示例
    参考: 如何将 main_window_v2.py 迁移到使用 strings.py
    """
    
    # 假设你在 main_window_v2.py 中有以下代码:
    """
    # 原来的写法:
    title_label = QLabel("引文智能匹配系统")
    subtitle_label = QLabel("Ancient Text Citation Analysis Platform")
    start_btn = QPushButton("开始智能匹配")
    
    # 新的写法:
    from ui.strings import get_string as _
    
    title_label = QLabel(_('main_title'))
    subtitle_label = QLabel(_('main_subtitle'))
    start_btn = QPushButton(_('btn_start_matching'))
    """
    
    # 假设你在 UploadCard 创建时有:
    """
    # 原来的写法:
    self.source_card = UploadCard(
        title_en="SOURCE DOCUMENTS",
        title_cn="原典文献",
        subtitle="Original Ancient Texts • 原书",
        footer_text="Powered by 引典团队"
    )
    
    # 新的写法:
    self.source_card = UploadCard(
        title_en=_('source_card_title_en'),
        title_cn=_('source_card_title_cn'),
        subtitle=_('source_card_subtitle'),
        footer_text=_('source_card_footer')
    )
    """
    pass


# ============ 示例 7: Toast 通知使用 ============
def example_toast_usage():
    """
    Toast 通知中使用字符串
    """
    from ui.components.toast_notification import ToastManager
    
    # 假设在 MainWindow 中
    # self.toast = ToastManager(self)
    
    def on_files_added(self, count: int, doc_type: str):
        type_name = "原书" if doc_type == "source" else "古籍库"
        
        # 使用字符串模板
        message = get_string('toast_file_added', count=count, type=type_name)
        # self.toast.success(message)


# ============ 运行所有示例 ============
if __name__ == '__main__':
    print("=" * 60)
    print("引典 v2.0 - 界面文字使用示例")
    print("=" * 60)
    
    # 示例 1: 基础使用
    print("\n" + "=" * 60)
    print("示例 1: 基础使用")
    print("=" * 60)
    example_basic_usage()
    
    # 示例 2: 语言切换
    print("\n" + "=" * 60)
    example_language_switch()
    
    # 示例 4: 调试和查找
    print("\n" + "=" * 60)
    example_debug()
    
    # 示例 5: 自定义文字
    print("\n" + "=" * 60)
    print("示例 5: 添加自定义文字")
    print("=" * 60)
    example_add_custom_strings()
    
    print("\n" + "=" * 60)
    print("所有示例运行完成!")
    print("=" * 60)

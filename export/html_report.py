"""
HTML报告生成器
生成墨香书斋风格的HTML报告
完整移植原项目 scripts/07_generate_report.py 的功能:
- 文本高亮匹配
- PDF跳转链接
- 行号标注
- 侧边栏交互（统计总览、筛选滑块、快速导航网格）
- 三视图切换（按页码/置信度/匹配长度）
- 分页功能
- 展开/收起
- 深色/浅色主题

新增Jinja2模板支持:
- default: 默认模板，简洁美观
- compact: 紧凑模板，表格式数据展示
- academic: 学术模板，带脚注引用
- native: 原生详细模板（原有功能，带所有交互特性）
"""
import os
import json
from datetime import datetime
from html import escape
from typing import List, Dict, Any, Optional, Tuple

from models.project import Project
from models.document import DocumentManager, Document
from models.match_result import MatchResultManager, MatchResult
from export.highlight_utils import (
    find_matching_spans,
    highlight_text,
    highlight_ocr_lines_with_target,
    highlight_text_by_lines,
    calculate_match_length,
)

# Jinja2 模板支持
try:
    from jinja2 import Environment, FileSystemLoader, select_autoescape
    JINJA2_AVAILABLE: bool = True
except ImportError:
    JINJA2_AVAILABLE = False

# 模板目录
TEMPLATE_DIR: str = os.path.join(os.path.dirname(__file__), "templates")


def get_jinja_env() -> Optional["Environment"]:
    """
    获取Jinja2环境

    Returns:
        Jinja2 Environment对象，如果jinja2未安装则返回None
    """
    if not JINJA2_AVAILABLE:
        return None

    if not os.path.exists(TEMPLATE_DIR):
        os.makedirs(TEMPLATE_DIR, exist_ok=True)

    return Environment(
        loader=FileSystemLoader(TEMPLATE_DIR),
        autoescape=select_autoescape(['html', 'xml'])
    )


def get_available_templates() -> List[str]:
    """
    获取可用模板列表

    Returns:
        模板名称列表，总是包含"native"（原生详细模板）
    """
    templates = ["native"]  # 原生模板总是可用

    if os.path.exists(TEMPLATE_DIR):
        for f in os.listdir(TEMPLATE_DIR):
            if f.endswith('.html'):
                template_name = f[:-5]  # 移除 .html 后缀
                if template_name not in templates:
                    templates.append(template_name)

    return templates


def get_template_display_names() -> Dict[str, str]:
    """
    获取模板显示名称

    Returns:
        模板名称到显示名称的映射字典
    """
    return {
        "native": "原生详细 (交互式)",
        "default": "默认模板",
        "compact": "紧凑表格",
        "academic": "学术论文",
    }


class HTMLReportGenerator:
    """HTML报告生成器"""

    # 置信度阈值
    HIGH_CONFIDENCE: float = 0.9
    MEDIUM_CONFIDENCE: float = 0.6

    # 每页显示数量
    PAGE_SIZE: int = 30
    # 每个页面区块默认显示的匹配数
    VISIBLE_PER_SECTION: int = 3

    project: Project
    doc_manager: DocumentManager
    match_manager: MatchResultManager

    def __init__(self, project: Project) -> None:
        """
        初始化报告生成器

        Args:
            project: 项目对象
        """
        self.project = project
        self.doc_manager = DocumentManager(project.db_path)
        self.match_manager = MatchResultManager(project.db_path)

    def generate(self, template: str = "native") -> str:
        """
        生成HTML报告

        Args:
            template: 模板名称，可选值:
                - "native": 原生详细模板（默认，带所有交互特性）
                - "default": 默认Jinja2模板
                - "compact": 紧凑表格模板
                - "academic": 学术论文模板

        Returns:
            报告文件路径
        """
        # 获取数据
        matches: List[MatchResult] = self.match_manager.get_all_matches()
        stats: Dict[str, Any] = self.match_manager.get_match_statistics()

        # 获取文档信息
        docs: Dict[int, Document] = {d.id: d for d in self.doc_manager.get_all_documents()}

        html: str
        # 如果使用Jinja2模板
        if template != "native" and JINJA2_AVAILABLE:
            html = self._generate_with_template(template, matches, stats, docs)
        else:
            # 使用原生详细模板
            # 按源页码分组
            matches_by_page: Dict[int, List[MatchResult]] = {}
            for m in matches:
                page: int = m.source_page
                if page not in matches_by_page:
                    matches_by_page[page] = []
                matches_by_page[page].append(m)

            # 按置信度和匹配长度排序
            all_matches_with_length: List[Dict[str, Any]] = []
            for m in matches:
                match_length: int = calculate_match_length(m.source_text, m.target_text)
                all_matches_with_length.append({
                    'match': m,
                    'match_length': match_length,
                })

            matches_by_conf: List[Dict[str, Any]] = sorted(all_matches_with_length, key=lambda x: x['match'].confidence, reverse=True)
            matches_by_length: List[Dict[str, Any]] = sorted(all_matches_with_length, key=lambda x: x['match_length'], reverse=True)

            # 生成原生HTML
            html = self._generate_html(matches, matches_by_page, matches_by_conf, matches_by_length, stats, docs)

        # 保存文件
        # 根据模板类型使用不同的文件名
        filename: str
        if template == "native":
            filename = "report.html"
        else:
            filename = f"report_{template}.html"

        output_path: str = os.path.join(self.project.output_dir, filename)
        os.makedirs(self.project.output_dir, exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)

        return output_path

    def _generate_with_template(self, template_name: str, matches: List[MatchResult],
                                 stats: Dict[str, Any], docs: Dict[int, Document]) -> str:
        """
        使用Jinja2模板生成HTML

        Args:
            template_name: 模板名称
            matches: 匹配结果列表
            stats: 统计信息
            docs: 文档映射

        Returns:
            生成的HTML字符串
        """
        env: Optional["Environment"] = get_jinja_env()
        if not env:
            raise RuntimeError("Jinja2未安装，无法使用模板功能")

        template_file: str = f"{template_name}.html"
        template: Any
        try:
            template = env.get_template(template_file)
        except Exception as e:
            # 如果模板不存在，尝试使用默认模板
            try:
                template = env.get_template("default.html")
            except Exception:
                raise RuntimeError(f"无法加载模板 '{template_name}': {e}")

        # 准备模板数据
        match_data: List[Dict[str, Any]] = []
        for m in matches:
            # 确定置信度类别
            conf_class: str
            if m.confidence >= self.HIGH_CONFIDENCE:
                conf_class = "high"
            elif m.confidence >= self.MEDIUM_CONFIDENCE:
                conf_class = "medium"
            else:
                conf_class = "low"

            # 获取目标文档名称
            target_doc: Optional[Document] = docs.get(m.target_doc_id)
            target_name: str = target_doc.display_name if target_doc else f"文档{m.target_doc_id}"

            match_data.append({
                "id": m.id,
                "confidence": m.confidence,
                "confidence_class": conf_class,
                "source_page": m.source_page,
                "target_page": m.target_page,
                "source_text": m.source_text,
                "target_text": m.target_text,
                "match_type": m.match_type,
                "target_doc_name": target_name,
            })

        # 渲染模板
        html: str = template.render(
            title=f"古籍引文匹配報告 - {self.project.name}",
            project_name=self.project.name,
            generated_at=datetime.now().strftime('%Y年%m月%d日 %H:%M:%S'),
            total_matches=stats['total'],
            high_count=stats['high_confidence'],
            medium_count=stats['medium_confidence'],
            low_count=stats['low_confidence'],
            matches=match_data,
            stats=stats,
        )

        return html

    def _get_ocr_lines(self, doc: Optional[Document], page: int) -> Optional[List[str]]:
        """
        获取OCR文本行

        Args:
            doc: 文档对象
            page: 页码

        Returns:
            文本行列表，如果不存在返回None
        """
        if not doc:
            return None

        # 构建OCR文件路径
        doc_name: str = os.path.splitext(os.path.basename(doc.path))[0] if doc.path else f"doc_{doc.id}"
        ocr_dir: str = os.path.join(self.project.project_dir, "ocr", f"target_{doc_name}")

        # 尝试多种可能的路径格式
        possible_paths: List[str] = [
            os.path.join(ocr_dir, f"page_{page:04d}.txt"),
            os.path.join(self.project.project_dir, "ocr", f"target_{doc.id}", f"page_{page:04d}.txt"),
        ]

        for txt_path in possible_paths:
            if os.path.exists(txt_path):
                try:
                    with open(txt_path, 'r', encoding='utf-8') as f:
                        return f.read().split('\n')
                except Exception:
                    pass

        return None

    def _generate_match_card(self, m: MatchResult, docs: Dict[int, Document],
                             show_source_page: bool = False,
                             show_match_length: bool = True) -> str:
        """生成匹配卡片HTML"""
        conf_class: str = 'high' if m.confidence >= self.HIGH_CONFIDENCE else (
            'medium' if m.confidence >= self.MEDIUM_CONFIDENCE else 'low')

        match_length: int = calculate_match_length(m.source_text, m.target_text)

        # 高亮源文本
        source_spans: List[Tuple[int, int]]
        target_spans: List[Tuple[int, int]]
        source_spans, target_spans = find_matching_spans(m.source_text, m.target_text)
        source_highlighted: str = highlight_text(m.source_text, source_spans, 150)

        # 获取OCR行并高亮
        target_doc: Optional[Document] = docs.get(m.target_doc_id)
        ocr_lines: Optional[List[str]] = self._get_ocr_lines(target_doc, m.target_page)

        target_by_lines: str
        if ocr_lines:
            target_by_lines = highlight_ocr_lines_with_target(ocr_lines, m.target_text)
        else:
            target_by_lines = highlight_text_by_lines(m.target_text, target_spans)

        # 获取文档名称和PDF链接
        target_name: str = target_doc.display_name if target_doc else f"文档{m.target_doc_id}"
        pdf_link: str = target_doc.get_pdf_file_url(m.target_page) if target_doc else ""
        display_name: str = target_doc.get_pdf_display_name(12) if target_doc else target_name[:12]

        # 匹配类型标签
        type_labels: Dict[str, str] = {'whoosh': '索引', 'simhash': '哈希', 'combined': '综合'}
        type_label: str = type_labels.get(m.match_type, m.match_type)

        # 置信度百分比
        conf_percent: int = int(m.confidence * 100)

        # 页面标签
        source_label: str = f"第 {m.source_page} 葉" if show_source_page else "原文"

        # 匹配长度徽章
        length_badge: str = f'<span class="seal-badge length">{match_length}字</span>' if show_match_length else ''

        # PDF链接HTML
        pdf_html: str
        if pdf_link:
            pdf_html = f'''
                <a href="{pdf_link}" target="_blank" class="pdf-link" title="查閱原典">
                    <span class="pdf-icon">冊</span>
                    <span class="pdf-text">{display_name} · 第{m.target_page}頁</span>
                </a>
            '''
        else:
            pdf_html = f'''
                <span class="pdf-link disabled">
                    <span class="pdf-icon">冊</span>
                    <span class="pdf-text">{display_name} · 第{m.target_page}頁</span>
                </span>
            '''

        return f'''
        <article class="match-card {conf_class}" data-match-length="{match_length}" data-confidence="{m.confidence:.3f}">
            <div class="card-header">
                <div class="card-badges">
                    <span class="seal-badge type-{m.match_type}">{type_label}</span>
                    <span class="seal-badge conf-{conf_class}">{conf_percent}%</span>
                    {length_badge}
                    <span class="page-label">{source_label}</span>
                </div>
                {pdf_html}
            </div>
            <div class="card-body">
                <div class="source-text">{source_highlighted}</div>
                <div class="ocr-content">{target_by_lines}</div>
            </div>
        </article>
'''

    def _generate_html(self, matches: List[MatchResult],
                       matches_by_page: Dict[int, List[MatchResult]],
                       matches_by_conf: List[Dict[str, Any]],
                       matches_by_length: List[Dict[str, Any]],
                       stats: Dict[str, Any], docs: Dict[int, Document]) -> str:
        """生成完整HTML"""
        total: int = stats['total']
        high: int = stats['high_confidence']
        medium: int = stats['medium_confidence']
        low: int = stats['low_confidence']
        type_counts: Dict[str, int] = stats.get('by_type', {})

        # 分页计算
        conf_total_pages = (len(matches_by_conf) + self.PAGE_SIZE - 1) // self.PAGE_SIZE
        len_total_pages = (len(matches_by_length) + self.PAGE_SIZE - 1) // self.PAGE_SIZE

        html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>古籍引文匹配報告 · {self.project.name}</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Ma+Shan+Zheng&family=ZCOOL+XiaoWei&family=Noto+Serif+SC:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
{self._get_css()}
    </style>
</head>
<body>
    <header class="header">
        <div class="header-content">
            <div class="header-brand">
                <h1 class="header-title">古籍引文匹配</h1>
                <span class="header-subtitle">{self.project.name} · {datetime.now().strftime('%Y年%m月%d日')}</span>
            </div>
            <div class="header-actions">
                <button class="theme-btn" onclick="toggleTheme()">
                    <span id="theme-icon">☾</span>
                    <span>切換</span>
                </button>
            </div>
        </div>
    </header>

    <div class="main-container">
        <aside class="sidebar" id="sidebar">
            <div class="sidebar-panel">
                <div class="panel-header">
                    <h3 class="panel-title">數據總覽</h3>
                </div>
                <div class="panel-body">
                    <div class="stats-grid">
                        <div class="stat-box">
                            <div class="stat-value">{total:,}</div>
                            <div class="stat-label">總匹配</div>
                        </div>
                        <div class="stat-box">
                            <div class="stat-value">{len(matches_by_page)}</div>
                            <div class="stat-label">源書頁</div>
                        </div>
                        <div class="stat-box">
                            <div class="stat-value">{high + medium:,}</div>
                            <div class="stat-label">高質量</div>
                        </div>
                        <div class="stat-box">
                            <div class="stat-value">{type_counts.get('whoosh', 0):,}</div>
                            <div class="stat-label">索引匹配</div>
                        </div>
                    </div>
                </div>
            </div>

            <div class="sidebar-panel">
                <div class="panel-header">
                    <h3 class="panel-title">置信度分布</h3>
                </div>
                <div class="panel-body">
                    <div class="conf-bar">
                        <div class="conf-segment high" style="width: {100*high/total if total else 0:.1f}%"></div>
                        <div class="conf-segment medium" style="width: {100*medium/total if total else 0:.1f}%"></div>
                        <div class="conf-segment low" style="width: {100*low/total if total else 0:.1f}%"></div>
                    </div>
                    <div class="conf-legend">
                        <div class="conf-item">
                            <span class="conf-dot high"></span>
                            <span>高置信 ({high:,})</span>
                        </div>
                        <div class="conf-item">
                            <span class="conf-dot medium"></span>
                            <span>中置信 ({medium:,})</span>
                        </div>
                        <div class="conf-item">
                            <span class="conf-dot low"></span>
                            <span>低置信 ({low:,})</span>
                        </div>
                    </div>
                </div>
            </div>

            <div class="sidebar-panel">
                <div class="panel-header">
                    <h3 class="panel-title">篩選條件</h3>
                </div>
                <div class="panel-body">
                    <div class="filter-group">
                        <div class="filter-row">
                            <span class="filter-label">最小匹配</span>
                            <input type="range" class="range-input" id="min-length-slider"
                                   min="0" max="30" value="5" oninput="filterByMinLength(this.value)">
                            <span class="filter-badge" id="min-length-value">5</span>
                        </div>
                        <div class="filter-result">
                            顯示 <strong id="visible-count">{total:,}</strong> 條匹配
                        </div>
                    </div>
                </div>
            </div>

            <div class="sidebar-panel">
                <div class="panel-header">
                    <h3 class="panel-title">快速導航</h3>
                </div>
                <div class="panel-body">
                    <div class="nav-grid">
'''
        # 页码导航
        for page in sorted(matches_by_page.keys()):
            page_matches = matches_by_page[page]
            has_high = any(m.confidence >= self.HIGH_CONFIDENCE for m in page_matches)
            has_medium = any(self.MEDIUM_CONFIDENCE <= m.confidence < self.HIGH_CONFIDENCE for m in page_matches)
            css_class = 'has-high' if has_high else ('has-medium' if has_medium else '')
            html += f'                        <a href="#page-{page}" class="nav-btn {css_class}">{page}</a>\n'

        html += '''                    </div>
                </div>
            </div>
        </aside>

        <main class="content">
            <div class="tabs">
                <button class="tab-btn active" onclick="switchTab('by-page')">按頁碼瀏覽</button>
                <button class="tab-btn" onclick="switchTab('by-confidence')">按置信度</button>
                <button class="tab-btn" onclick="switchTab('by-length')">按匹配長度</button>
            </div>

            <div id="by-page" class="tab-content active">
'''

        # 按页码生成内容
        for page in sorted(matches_by_page.keys()):
            page_matches = matches_by_page[page]
            if not page_matches:
                continue

            # 按匹配长度排序
            matches_with_length = []
            for m in page_matches:
                m_length = calculate_match_length(m.source_text, m.target_text)
                matches_with_length.append((m, m_length))
            sorted_matches = sorted(matches_with_length, key=lambda x: x[1], reverse=True)

            # 获取源文本摘要
            source_excerpt = ""
            if sorted_matches:
                source_excerpt = sorted_matches[0][0].source_text[:350]
                if len(sorted_matches[0][0].source_text) > 350:
                    source_excerpt += '...'

            html += f'''
                <section class="page-section" id="page-{page}">
                    <div class="page-header">
                        <h2 class="page-title">第 {page} 葉</h2>
                        <div class="page-meta">{len(page_matches)} 處匹配</div>
                    </div>
                    <div class="page-excerpt">{escape(source_excerpt)}</div>
                    <div class="matches-list">
'''
            # 显示前几条
            for m, _ in sorted_matches[:self.VISIBLE_PER_SECTION]:
                html += self._generate_match_card(m, docs, show_match_length=True)

            # 隐藏的匹配
            if len(sorted_matches) > self.VISIBLE_PER_SECTION:
                html += f'''
                        <div class="hidden-matches" id="hidden-{page}">
'''
                for m, _ in sorted_matches[self.VISIBLE_PER_SECTION:]:
                    html += self._generate_match_card(m, docs, show_match_length=True)

                html += f'''
                        </div>
                        <button class="expand-btn" onclick="toggleMatches({page}, this)">
                            展開其餘 {len(sorted_matches) - self.VISIBLE_PER_SECTION} 處匹配
                        </button>
'''

            html += '''                    </div>
                </section>
'''

        html += '''            </div>

            <div id="by-confidence" class="tab-content">
                <div class="section-header">
                    <h2 class="section-title">按置信度排序</h2>
                    <p class="section-subtitle">共 {} 處匹配，由高至低排列</p>
                </div>
                <div class="pagination" id="conf-pagination"></div>
                <div id="conf-matches">
'''.format(total)

        # 按置信度分页生成
        for page_num in range(conf_total_pages):
            start_idx = page_num * self.PAGE_SIZE
            end_idx = min(start_idx + self.PAGE_SIZE, len(matches_by_conf))
            display_style = '' if page_num == 0 else 'display:none;'

            html += f'                    <div class="matches-list conf-page" id="conf-page-{page_num}" style="{display_style}">\n'

            for item in matches_by_conf[start_idx:end_idx]:
                html += self._generate_match_card(item['match'], docs, show_source_page=True, show_match_length=True)

            html += '                    </div>\n'

        html += f'''                </div>
                <div class="pagination" id="conf-pagination-bottom"></div>
            </div>

            <div id="by-length" class="tab-content">
                <div class="section-header">
                    <h2 class="section-title">按匹配長度排序</h2>
                    <p class="section-subtitle">共 {total} 處匹配，由多至少排列</p>
                </div>
                <div class="pagination" id="len-pagination"></div>
                <div id="len-matches">
'''

        # 按长度分页生成
        for page_num in range(len_total_pages):
            start_idx = page_num * self.PAGE_SIZE
            end_idx = min(start_idx + self.PAGE_SIZE, len(matches_by_length))
            display_style = '' if page_num == 0 else 'display:none;'

            html += f'                    <div class="matches-list len-page" id="len-page-{page_num}" style="{display_style}">\n'

            for item in matches_by_length[start_idx:end_idx]:
                html += self._generate_match_card(item['match'], docs, show_source_page=True, show_match_length=True)

            html += '                    </div>\n'

        html += f'''                </div>
                <div class="pagination" id="len-pagination-bottom"></div>
            </div>
        </main>
    </div>

    <button class="mobile-toggle" onclick="toggleSidebar()">目</button>

    <button class="back-top" id="backTop" onclick="scrollToTop()">上</button>

    <footer class="footer">
        <p>引典 - 古籍引文匹配系統</p>
        <p>生成時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    </footer>

    <script>
{self._get_javascript(total, conf_total_pages, len_total_pages)}
    </script>
</body>
</html>
'''

        return html

    def _get_css(self) -> str:
        """获取完整的CSS样式

        Returns:
            CSS样式字符串
        """
        return '''
        /* ═══════════════════════════════════════════════════════════════
           墨香书斋 · 古籍引文匹配系统
           设计理念：融合传统书法美学与现代界面设计
           ═══════════════════════════════════════════════════════════════ */

        :root {
            /* 墨色系 - 传统中国墨色层次 */
            --ink-deepest: #1a1a1a;
            --ink-deep: #2d2d2d;
            --ink-medium: #4a4a4a;
            --ink-light: #6b6b6b;
            --ink-faint: #8a8a8a;

            /* 纸色系 - 宣纸与古纸色 */
            --paper-white: #faf8f5;
            --paper-cream: #f5f1ea;
            --paper-aged: #ebe5d9;
            --paper-antique: #ddd5c4;
            --paper-dark: #c9bea8;

            /* 朱砂与印泥色 - 传统红色 */
            --vermillion: #c13d2e;
            --vermillion-light: #d85a4a;
            --vermillion-dark: #9e2f23;

            /* 靛蓝与青色 - 青花瓷色 */
            --indigo: #2c4a6e;
            --indigo-light: #3d5f8a;

            /* 其他传统色 */
            --gold: #c9a55c;
            --gold-light: #d4b87a;
            --jade: #5a9a7a;
            --jade-light: #7ab89a;

            /* 间距与圆角 */
            --space-xs: 4px;
            --space-sm: 8px;
            --space-md: 16px;
            --space-lg: 24px;
            --space-xl: 32px;
            --space-2xl: 48px;

            --radius-sm: 2px;
            --radius-md: 4px;
            --radius-lg: 8px;

            /* 阴影 */
            --shadow-paper: 0 1px 3px rgba(45, 45, 45, 0.08), 0 4px 12px rgba(45, 45, 45, 0.04);
            --shadow-card: 0 2px 8px rgba(45, 45, 45, 0.1), 0 8px 24px rgba(45, 45, 45, 0.06);
            --shadow-float: 0 4px 16px rgba(45, 45, 45, 0.15), 0 12px 40px rgba(45, 45, 45, 0.1);

            /* 动画 */
            --ease-out: cubic-bezier(0.22, 1, 0.36, 1);
            --ease-in-out: cubic-bezier(0.65, 0, 0.35, 1);
        }

        [data-theme="dark"] {
            --paper-white: #1e1e1e;
            --paper-cream: #252525;
            --paper-aged: #2d2d2d;
            --paper-antique: #353535;
            --paper-dark: #404040;

            --ink-deepest: #f5f1ea;
            --ink-deep: #e8e2d6;
            --ink-medium: #c9c1b3;
            --ink-light: #a09686;
            --ink-faint: #7a7066;

            --shadow-paper: 0 1px 3px rgba(0, 0, 0, 0.2), 0 4px 12px rgba(0, 0, 0, 0.15);
            --shadow-card: 0 2px 8px rgba(0, 0, 0, 0.25), 0 8px 24px rgba(0, 0, 0, 0.2);
        }

        /* 基础样式 */
        *, *::before, *::after {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        html {
            scroll-behavior: smooth;
            font-size: 16px;
        }

        body {
            font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', serif;
            background: var(--paper-cream);
            color: var(--ink-deep);
            line-height: 1.8;
            min-height: 100vh;
            position: relative;
            overflow-x: hidden;
        }

        /* 宣纸纹理背景 */
        body::before {
            content: '';
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background-image:
                url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)'/%3E%3C/svg%3E");
            opacity: 0.03;
            pointer-events: none;
            z-index: 0;
        }

        /* 页眉 - 牌匾风格 */
        .header {
            position: sticky;
            top: 0;
            z-index: 100;
            background: linear-gradient(180deg, var(--ink-deepest) 0%, var(--ink-deep) 100%);
            border-bottom: 3px solid var(--gold);
            box-shadow: var(--shadow-float);
        }

        .header::after {
            content: '';
            position: absolute;
            bottom: -6px;
            left: 0;
            right: 0;
            height: 3px;
            background: linear-gradient(90deg, transparent, var(--gold-light), transparent);
        }

        .header-content {
            max-width: 1400px;
            margin: 0 auto;
            padding: var(--space-lg) var(--space-xl);
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: var(--space-lg);
        }

        .header-brand {
            display: flex;
            flex-direction: column;
            gap: var(--space-xs);
        }

        .header-title {
            font-family: 'Ma Shan Zheng', 'ZCOOL XiaoWei', cursive;
            font-size: 1.75rem;
            font-weight: 400;
            color: var(--paper-cream);
            letter-spacing: 0.15em;
            text-shadow: 0 2px 4px rgba(0,0,0,0.3);
        }

        .header-subtitle {
            font-size: 0.8rem;
            color: var(--gold-light);
            letter-spacing: 0.1em;
            opacity: 0.9;
        }

        .header-actions {
            display: flex;
            align-items: center;
            gap: var(--space-md);
        }

        .theme-btn {
            background: transparent;
            border: 1px solid var(--gold);
            color: var(--gold-light);
            padding: var(--space-sm) var(--space-md);
            font-family: inherit;
            font-size: 0.8rem;
            cursor: pointer;
            transition: all 0.3s var(--ease-out);
            display: flex;
            align-items: center;
            gap: var(--space-sm);
        }

        .theme-btn:hover {
            background: var(--gold);
            color: var(--ink-deepest);
        }

        /* 主体布局 */
        .main-container {
            max-width: 1400px;
            margin: 0 auto;
            padding: var(--space-xl);
            display: grid;
            grid-template-columns: 260px 1fr;
            gap: var(--space-xl);
            position: relative;
            z-index: 1;
        }

        @media (max-width: 1024px) {
            .main-container {
                grid-template-columns: 1fr;
                padding: var(--space-md);
            }
        }

        /* 侧边栏 - 卷轴风格 */
        .sidebar {
            position: sticky;
            top: 100px;
            height: fit-content;
            max-height: calc(100vh - 120px);
            overflow-y: auto;
            display: flex;
            flex-direction: column;
            gap: var(--space-lg);
        }

        @media (max-width: 1024px) {
            .sidebar {
                display: none;
            }
            .sidebar.mobile-open {
                display: flex;
                position: fixed;
                top: 0;
                left: 0;
                right: 0;
                bottom: 0;
                z-index: 200;
                background: var(--paper-cream);
                padding: var(--space-xl);
                overflow-y: auto;
            }
        }

        .sidebar-panel {
            background: var(--paper-white);
            border: 1px solid var(--paper-antique);
            box-shadow: var(--shadow-paper);
            position: relative;
            overflow: hidden;
        }

        .sidebar-panel::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 3px;
            background: linear-gradient(90deg, var(--vermillion), var(--vermillion-light), var(--vermillion));
        }

        .panel-header {
            padding: var(--space-md);
            border-bottom: 1px solid var(--paper-antique);
            background: var(--paper-aged);
        }

        .panel-title {
            font-family: 'ZCOOL XiaoWei', 'Ma Shan Zheng', serif;
            font-size: 0.9rem;
            font-weight: 400;
            color: var(--ink-medium);
            letter-spacing: 0.1em;
        }

        .panel-body {
            padding: var(--space-md);
        }

        /* 统计数字 */
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: var(--space-sm);
        }

        .stat-box {
            text-align: center;
            padding: var(--space-md) var(--space-sm);
            background: var(--paper-aged);
            border: 1px solid var(--paper-antique);
            position: relative;
        }

        .stat-box::before {
            content: '';
            position: absolute;
            top: 4px;
            left: 4px;
            right: 4px;
            bottom: 4px;
            border: 1px solid var(--paper-dark);
            pointer-events: none;
        }

        .stat-value {
            font-family: 'Ma Shan Zheng', serif;
            font-size: 1.5rem;
            color: var(--vermillion);
            line-height: 1.2;
        }

        .stat-label {
            font-size: 0.7rem;
            color: var(--ink-light);
            margin-top: var(--space-xs);
            letter-spacing: 0.05em;
        }

        /* 置信度分布 */
        .conf-bar {
            height: 8px;
            display: flex;
            overflow: hidden;
            margin: var(--space-md) 0;
            border: 1px solid var(--paper-antique);
        }

        .conf-segment {
            transition: width 0.5s var(--ease-out);
        }
        .conf-segment.high { background: var(--jade); }
        .conf-segment.medium { background: var(--gold); }
        .conf-segment.low { background: var(--ink-faint); }

        .conf-legend {
            display: flex;
            flex-direction: column;
            gap: var(--space-sm);
        }

        .conf-item {
            display: flex;
            align-items: center;
            gap: var(--space-sm);
            font-size: 0.75rem;
            color: var(--ink-medium);
        }

        .conf-dot {
            width: 8px;
            height: 8px;
            border-radius: 1px;
        }
        .conf-dot.high { background: var(--jade); }
        .conf-dot.medium { background: var(--gold); }
        .conf-dot.low { background: var(--ink-faint); }

        /* 筛选控件 */
        .filter-group {
            display: flex;
            flex-direction: column;
            gap: var(--space-md);
        }

        .filter-row {
            display: flex;
            align-items: center;
            gap: var(--space-sm);
        }

        .filter-label {
            font-size: 0.75rem;
            color: var(--ink-medium);
            min-width: 60px;
        }

        .range-input {
            flex: 1;
            -webkit-appearance: none;
            height: 4px;
            background: var(--paper-antique);
            border-radius: 2px;
            outline: none;
        }

        .range-input::-webkit-slider-thumb {
            -webkit-appearance: none;
            width: 16px;
            height: 16px;
            background: var(--vermillion);
            border-radius: 2px;
            cursor: pointer;
            box-shadow: 0 2px 4px rgba(0,0,0,0.2);
            transition: transform 0.2s var(--ease-out);
        }

        .range-input::-webkit-slider-thumb:hover {
            transform: scale(1.15);
        }

        .filter-badge {
            background: var(--vermillion);
            color: var(--paper-white);
            padding: 2px 8px;
            font-size: 0.7rem;
            font-weight: 500;
            min-width: 32px;
            text-align: center;
        }

        .filter-result {
            text-align: center;
            padding: var(--space-md);
            background: var(--paper-aged);
            border: 1px solid var(--paper-antique);
            font-size: 0.8rem;
            color: var(--ink-medium);
        }

        .filter-result strong {
            display: block;
            font-family: 'Ma Shan Zheng', serif;
            font-size: 1.25rem;
            color: var(--vermillion);
            font-weight: 400;
        }

        /* 快速导航 */
        .nav-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(32px, 1fr));
            gap: 4px;
            max-height: 180px;
            overflow-y: auto;
            padding: 2px;
        }

        .nav-btn {
            aspect-ratio: 1;
            display: flex;
            align-items: center;
            justify-content: center;
            background: var(--paper-aged);
            border: 1px solid var(--paper-antique);
            font-size: 0.65rem;
            color: var(--ink-medium);
            cursor: pointer;
            transition: all 0.2s var(--ease-out);
            text-decoration: none;
        }

        .nav-btn:hover {
            background: var(--ink-deep);
            color: var(--paper-white);
            border-color: var(--ink-deep);
        }

        .nav-btn.has-high {
            background: var(--jade);
            color: var(--paper-white);
            border-color: var(--jade);
        }

        .nav-btn.has-medium {
            background: var(--gold);
            color: var(--ink-deepest);
            border-color: var(--gold);
        }

        /* 主内容区 */
        .content {
            min-width: 0;
        }

        /* 标签页导航 */
        .tabs {
            display: flex;
            gap: 2px;
            margin-bottom: var(--space-lg);
            background: var(--paper-antique);
            padding: 3px;
            border: 1px solid var(--paper-dark);
        }

        .tab-btn {
            flex: 1;
            padding: var(--space-sm) var(--space-md);
            border: none;
            background: transparent;
            color: var(--ink-medium);
            font-family: inherit;
            font-size: 0.85rem;
            cursor: pointer;
            transition: all 0.3s var(--ease-out);
            position: relative;
        }

        .tab-btn:hover {
            color: var(--ink-deep);
            background: var(--paper-cream);
        }

        .tab-btn.active {
            background: var(--paper-white);
            color: var(--vermillion);
            box-shadow: var(--shadow-paper);
        }

        .tab-btn.active::after {
            content: '';
            position: absolute;
            bottom: -3px;
            left: 50%;
            transform: translateX(-50%);
            width: 20px;
            height: 3px;
            background: var(--vermillion);
        }

        /* 标签内容 */
        .tab-content {
            display: none;
            animation: slideUp 0.4s var(--ease-out);
        }

        .tab-content.active {
            display: block;
        }

        @keyframes slideUp {
            from {
                opacity: 0;
                transform: translateY(20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        /* 页面区块 - 书页风格 */
        .page-section {
            background: var(--paper-white);
            margin-bottom: var(--space-lg);
            box-shadow: var(--shadow-card);
            position: relative;
            border: 1px solid var(--paper-antique);
        }

        /* 装订线效果 */
        .page-section::before {
            content: '';
            position: absolute;
            left: 0;
            top: 0;
            bottom: 0;
            width: 4px;
            background: repeating-linear-gradient(
                to bottom,
                var(--vermillion) 0px,
                var(--vermillion) 2px,
                transparent 2px,
                transparent 8px
            );
        }

        .page-header {
            padding: var(--space-md) var(--space-md) var(--space-md) var(--space-lg);
            background: linear-gradient(90deg, var(--paper-aged) 0%, var(--paper-cream) 100%);
            border-bottom: 1px solid var(--paper-antique);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .page-title {
            font-family: 'ZCOOL XiaoWei', serif;
            font-size: 1rem;
            font-weight: 400;
            color: var(--ink-deep);
            letter-spacing: 0.05em;
        }

        .page-meta {
            font-size: 0.7rem;
            color: var(--ink-light);
            background: var(--paper-white);
            padding: 2px 8px;
            border: 1px solid var(--paper-antique);
        }

        .page-excerpt {
            padding: var(--space-md) var(--space-md) var(--space-md) var(--space-lg);
            font-size: 0.85rem;
            line-height: 1.9;
            color: var(--ink-medium);
            max-height: 80px;
            overflow-y: auto;
            border-bottom: 1px dashed var(--paper-antique);
            background: var(--paper-cream);
        }

        .matches-list {
            padding: var(--space-md);
            padding-left: var(--space-lg);
            display: flex;
            flex-direction: column;
            gap: var(--space-md);
        }

        /* 匹配卡片 - 简洁风格 */
        .match-card {
            background: var(--paper-white);
            border: 1px solid var(--paper-antique);
            transition: all 0.2s var(--ease-out);
        }

        .match-card:hover {
            box-shadow: var(--shadow-paper);
        }

        .match-card.high { border-left: 3px solid var(--jade); }
        .match-card.medium { border-left: 3px solid var(--gold); }
        .match-card.low { border-left: 3px solid var(--ink-faint); }

        .card-header {
            padding: var(--space-sm) var(--space-md);
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid var(--paper-aged);
            gap: var(--space-sm);
            flex-wrap: wrap;
        }

        .card-badges {
            display: flex;
            gap: 6px;
            flex-wrap: wrap;
            align-items: center;
        }

        /* 简洁徽章 */
        .seal-badge {
            padding: 2px 8px;
            font-size: 0.65rem;
            font-weight: 500;
            border: 1px solid var(--paper-antique);
            background: var(--paper-cream);
            color: var(--ink-medium);
        }

        .seal-badge.type-whoosh,
        .seal-badge.type-simhash,
        .seal-badge.type-combined {
            color: var(--ink-medium);
        }

        .seal-badge.conf-high {
            color: var(--jade);
            border-color: var(--jade);
        }

        .seal-badge.conf-medium {
            color: var(--gold);
            border-color: var(--gold);
        }

        .seal-badge.conf-low {
            color: var(--ink-faint);
        }

        .page-label {
            font-size: 0.7rem;
            color: var(--ink-light);
            margin-left: var(--space-sm);
        }

        /* PDF链接 */
        .pdf-link {
            display: flex;
            align-items: center;
            gap: var(--space-sm);
            padding: 4px 10px;
            background: var(--ink-deep);
            color: var(--paper-cream);
            text-decoration: none;
            font-size: 0.7rem;
            transition: all 0.2s var(--ease-out);
            white-space: nowrap;
        }

        .pdf-link:hover {
            background: var(--vermillion);
        }

        .pdf-link.disabled {
            background: var(--ink-faint);
            cursor: default;
        }

        .pdf-icon {
            font-family: 'Ma Shan Zheng', serif;
            font-size: 0.9rem;
        }

        .pdf-text {
            opacity: 0.9;
        }

        /* 卡片内容 */
        .card-body {
            padding: var(--space-md);
        }

        .source-text {
            font-size: 0.9rem;
            line-height: 1.8;
            color: var(--ink-deep);
            margin-bottom: var(--space-md);
            padding-bottom: var(--space-md);
            border-bottom: 1px dashed var(--paper-antique);
        }

        .ocr-content {
            max-height: 160px;
            overflow-y: auto;
            font-size: 0.85rem;
            line-height: 1.7;
        }

        .ocr-line {
            display: flex;
            align-items: baseline;
            padding: 2px 0;
            gap: var(--space-sm);
            color: var(--ink-medium);
        }

        .ocr-line.matching {
            color: var(--ink-deep);
        }

        .ocr-line.ellipsis {
            justify-content: center;
            color: var(--ink-faint);
            font-style: italic;
            padding: 1px 0;
            font-size: 0.8rem;
        }

        .ocr-line:not(.matching):not(.ellipsis) {
            opacity: 0.5;
        }

        .line-num {
            font-size: 0.6rem;
            color: var(--ink-faint);
            min-width: 16px;
            text-align: right;
            user-select: none;
        }

        /* 高亮标记 */
        mark {
            background: rgba(201, 165, 92, 0.35);
            color: var(--ink-deepest);
            padding: 1px 2px;
            border-radius: 2px;
        }

        [data-theme="dark"] mark {
            background: rgba(201, 165, 92, 0.4);
            color: var(--ink-deepest);
        }

        /* 展开更多按钮 */
        .expand-btn {
            width: 100%;
            padding: var(--space-md);
            border: 1px dashed var(--paper-dark);
            background: transparent;
            color: var(--ink-light);
            font-family: inherit;
            font-size: 0.8rem;
            cursor: pointer;
            transition: all 0.3s var(--ease-out);
        }

        .expand-btn:hover {
            border-color: var(--vermillion);
            color: var(--vermillion);
            background: rgba(193, 61, 46, 0.05);
        }

        .hidden-matches {
            display: none;
        }

        .hidden-matches.show {
            display: flex;
            flex-direction: column;
            gap: var(--space-md);
        }

        /* 分页 */
        .pagination {
            display: flex;
            justify-content: center;
            align-items: center;
            gap: var(--space-sm);
            padding: var(--space-xl);
            flex-wrap: wrap;
        }

        .page-btn {
            padding: var(--space-sm) var(--space-md);
            border: 1px solid var(--paper-antique);
            background: var(--paper-white);
            color: var(--ink-medium);
            font-family: inherit;
            font-size: 0.8rem;
            cursor: pointer;
            transition: all 0.2s var(--ease-out);
        }

        .page-btn:hover:not(:disabled) {
            border-color: var(--ink-deep);
            color: var(--ink-deep);
        }

        .page-btn.active {
            background: var(--ink-deep);
            border-color: var(--ink-deep);
            color: var(--paper-white);
        }

        .page-btn:disabled {
            opacity: 0.4;
            cursor: not-allowed;
        }

        .page-info {
            color: var(--ink-light);
            font-size: 0.75rem;
            padding: 0 var(--space-md);
        }

        /* 区块标题 */
        .section-header {
            margin-bottom: var(--space-lg);
        }

        .section-title {
            font-family: 'ZCOOL XiaoWei', serif;
            font-size: 1.1rem;
            font-weight: 400;
            color: var(--ink-deep);
            letter-spacing: 0.05em;
            position: relative;
            display: inline-block;
            padding-bottom: var(--space-sm);
        }

        .section-title::after {
            content: '';
            position: absolute;
            bottom: 0;
            left: 0;
            width: 100%;
            height: 2px;
            background: linear-gradient(90deg, var(--vermillion), transparent);
        }

        .section-subtitle {
            font-size: 0.8rem;
            color: var(--ink-light);
            margin-top: var(--space-sm);
        }

        /* 页脚 */
        .footer {
            text-align: center;
            padding: var(--space-2xl) var(--space-xl);
            color: var(--ink-light);
            font-size: 0.8rem;
            border-top: 1px solid var(--paper-antique);
            margin-top: var(--space-2xl);
            background: var(--paper-aged);
            position: relative;
        }

        .footer::before {
            content: '◆';
            position: absolute;
            top: -8px;
            left: 50%;
            transform: translateX(-50%);
            background: var(--paper-aged);
            padding: 0 var(--space-md);
            color: var(--paper-dark);
        }

        .footer p {
            margin-bottom: var(--space-sm);
        }

        /* 移动端菜单 */
        .mobile-toggle {
            display: none;
            position: fixed;
            bottom: var(--space-lg);
            right: var(--space-lg);
            width: 52px;
            height: 52px;
            background: var(--ink-deep);
            color: var(--paper-cream);
            border: 2px solid var(--gold);
            box-shadow: var(--shadow-float);
            cursor: pointer;
            z-index: 150;
            font-family: 'Ma Shan Zheng', serif;
            font-size: 1.25rem;
        }

        @media (max-width: 1024px) {
            .mobile-toggle {
                display: flex;
                align-items: center;
                justify-content: center;
            }
        }

        /* 返回顶部 */
        .back-top {
            position: fixed;
            bottom: var(--space-lg);
            right: calc(var(--space-lg) + 60px);
            width: 44px;
            height: 44px;
            background: var(--paper-white);
            color: var(--ink-medium);
            border: 1px solid var(--paper-antique);
            box-shadow: var(--shadow-card);
            cursor: pointer;
            z-index: 150;
            display: flex;
            align-items: center;
            justify-content: center;
            opacity: 0;
            visibility: hidden;
            transition: all 0.3s var(--ease-out);
            font-family: 'Ma Shan Zheng', serif;
        }

        .back-top.visible {
            opacity: 1;
            visibility: visible;
        }

        .back-top:hover {
            background: var(--ink-deep);
            color: var(--paper-cream);
            border-color: var(--ink-deep);
        }

        @media (max-width: 1024px) {
            .back-top {
                right: calc(var(--space-lg) + 64px);
            }
        }

        /* 滚动条 */
        ::-webkit-scrollbar {
            width: 6px;
            height: 6px;
        }

        ::-webkit-scrollbar-track {
            background: var(--paper-antique);
        }

        ::-webkit-scrollbar-thumb {
            background: var(--ink-faint);
            border-radius: 1px;
        }

        ::-webkit-scrollbar-thumb:hover {
            background: var(--ink-light);
        }

        /* 动画效果 */
        .highlight-flash {
            animation: inkSplash 0.8s var(--ease-out);
        }

        @keyframes inkSplash {
            0%, 100% { background: transparent; }
            50% { background: rgba(201, 165, 92, 0.3); }
        }

        /* 焦点状态 */
        *:focus-visible {
            outline: 2px solid var(--vermillion);
            outline-offset: 2px;
        }

        /* 打印样式 */
        @media print {
            .header, .sidebar, .tabs, .pagination, .expand-btn,
            .back-top, .mobile-toggle, .theme-btn {
                display: none !important;
            }
            .main-container {
                display: block;
                max-width: 100%;
            }
            .match-card {
                break-inside: avoid;
                page-break-inside: avoid;
            }
            body::before {
                display: none;
            }
        }
'''

    def _get_javascript(self, total: int, conf_total_pages: int, len_total_pages: int) -> str:
        """获取JavaScript代码

        Args:
            total: 总匹配数
            conf_total_pages: 置信度视图总页数
            len_total_pages: 匹配长度视图总页数

        Returns:
            JavaScript代码字符串
        """
        return f'''
        // 主题切换
        function toggleTheme() {{
            const html = document.documentElement;
            const current = html.getAttribute('data-theme');
            const next = current === 'dark' ? 'light' : 'dark';
            html.setAttribute('data-theme', next);
            localStorage.setItem('theme', next);
            document.getElementById('theme-icon').textContent = next === 'dark' ? '☀' : '☾';
        }}

        // 加载保存的主题
        const savedTheme = localStorage.getItem('theme') || 'light';
        document.documentElement.setAttribute('data-theme', savedTheme);
        document.getElementById('theme-icon').textContent = savedTheme === 'dark' ? '☀' : '☾';

        // 标签页切换
        function switchTab(tabId) {{
            document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
            document.querySelectorAll('.tab-btn').forEach(el => el.classList.remove('active'));

            document.getElementById(tabId).classList.add('active');
            event.target.classList.add('active');

            if (tabId === 'by-confidence') {{
                initConfPagination();
            }} else if (tabId === 'by-length') {{
                initLenPagination();
            }}
        }}

        // 展开/收起匹配
        function toggleMatches(pageId, btn) {{
            const hidden = document.getElementById('hidden-' + pageId);
            if (hidden.classList.contains('show')) {{
                hidden.classList.remove('show');
                btn.textContent = '展開其餘 ' + hidden.querySelectorAll('.match-card').length + ' 處匹配';
            }} else {{
                hidden.classList.add('show');
                btn.textContent = '收起';
            }}
        }}

        // 移动端侧边栏
        function toggleSidebar() {{
            document.getElementById('sidebar').classList.toggle('mobile-open');
        }}

        // 置信度分页
        const confTotalPages = {conf_total_pages};
        let confCurrentPage = 0;

        function initConfPagination() {{
            renderPagination('conf-pagination', confCurrentPage, confTotalPages, goToConfPage);
            renderPagination('conf-pagination-bottom', confCurrentPage, confTotalPages, goToConfPage);
        }}

        function goToConfPage(page) {{
            if (page < 0 || page >= confTotalPages) return;
            document.getElementById('conf-page-' + confCurrentPage).style.display = 'none';
            confCurrentPage = page;
            document.getElementById('conf-page-' + confCurrentPage).style.display = 'flex';
            initConfPagination();
            document.getElementById('by-confidence').scrollIntoView({{ behavior: 'smooth' }});
        }}

        // 长度分页
        const lenTotalPages = {len_total_pages};
        let lenCurrentPage = 0;

        function initLenPagination() {{
            renderPagination('len-pagination', lenCurrentPage, lenTotalPages, goToLenPage);
            renderPagination('len-pagination-bottom', lenCurrentPage, lenTotalPages, goToLenPage);
        }}

        function goToLenPage(page) {{
            if (page < 0 || page >= lenTotalPages) return;
            document.getElementById('len-page-' + lenCurrentPage).style.display = 'none';
            lenCurrentPage = page;
            document.getElementById('len-page-' + lenCurrentPage).style.display = 'flex';
            initLenPagination();
            document.getElementById('by-length').scrollIntoView({{ behavior: 'smooth' }});
        }}

        // 通用分页渲染
        function renderPagination(containerId, currentPage, totalPages, goToPageFn) {{
            const container = document.getElementById(containerId);
            if (!container) return;

            let html = '';
            html += `<button class="page-btn" onclick="${{goToPageFn.name}}(0)" ${{currentPage === 0 ? 'disabled' : ''}}>首</button>`;
            html += `<button class="page-btn" onclick="${{goToPageFn.name}}(${{currentPage - 1}})" ${{currentPage === 0 ? 'disabled' : ''}}>前</button>`;

            const startPage = Math.max(0, currentPage - 2);
            const endPage = Math.min(totalPages - 1, currentPage + 2);

            for (let i = startPage; i <= endPage; i++) {{
                html += `<button class="page-btn ${{i === currentPage ? 'active' : ''}}" onclick="${{goToPageFn.name}}(${{i}})">${{i + 1}}</button>`;
            }}

            html += `<button class="page-btn" onclick="${{goToPageFn.name}}(${{currentPage + 1}})" ${{currentPage >= totalPages - 1 ? 'disabled' : ''}}>後</button>`;
            html += `<button class="page-btn" onclick="${{goToPageFn.name}}(${{totalPages - 1}})" ${{currentPage >= totalPages - 1 ? 'disabled' : ''}}>末</button>`;
            html += `<span class="page-info">${{currentPage + 1}} / ${{totalPages}}</span>`;

            container.innerHTML = html;
        }}

        // 筛选功能
        let currentMinLength = 5;
        const totalMatchCount = {total};

        function filterByMinLength(minLength) {{
            currentMinLength = parseInt(minLength);
            document.getElementById('min-length-value').textContent = currentMinLength;

            let visibleCount = 0;
            document.querySelectorAll('.match-card[data-match-length]').forEach(el => {{
                const len = parseInt(el.dataset.matchLength);
                if (len >= currentMinLength) {{
                    el.style.display = '';
                    visibleCount++;
                }} else {{
                    el.style.display = 'none';
                }}
            }});

            document.getElementById('visible-count').textContent = visibleCount.toLocaleString();

            // 更新页面匹配计数
            document.querySelectorAll('.page-section').forEach(section => {{
                const matches = section.querySelectorAll('.match-card[data-match-length]');
                let pageVisible = 0;
                matches.forEach(m => {{
                    if (parseInt(m.dataset.matchLength) >= currentMinLength) {{
                        pageVisible++;
                    }}
                }});
                const meta = section.querySelector('.page-meta');
                if (meta) {{
                    meta.textContent = pageVisible + ' 處匹配';
                }}
            }});
        }}

        // 返回顶部
        function scrollToTop() {{
            window.scrollTo({{ top: 0, behavior: 'smooth' }});
        }}

        // 滚动显示返回顶部按钮
        window.addEventListener('scroll', function() {{
            const backTop = document.getElementById('backTop');
            if (window.scrollY > 400) {{
                backTop.classList.add('visible');
            }} else {{
                backTop.classList.remove('visible');
            }}
        }});

        // 键盘快捷键
        document.addEventListener('keydown', function(e) {{
            if (e.key === 't' && !e.target.matches('input, textarea')) {{
                toggleTheme();
            }}
            if (e.key === 'Home' && !e.target.matches('input, textarea')) {{
                scrollToTop();
            }}
        }});

        // 初始化
        document.addEventListener('DOMContentLoaded', function() {{
            initConfPagination();
            initLenPagination();
            filterByMinLength(5);

            // 平滑滚动到锚点
            document.querySelectorAll('a[href^="#"]').forEach(anchor => {{
                anchor.addEventListener('click', function(e) {{
                    e.preventDefault();
                    const target = document.querySelector(this.getAttribute('href'));
                    if (target) {{
                        target.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
                        target.classList.add('highlight-flash');
                        setTimeout(() => target.classList.remove('highlight-flash'), 800);
                    }}
                }});
            }});
        }});
'''

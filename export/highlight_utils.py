"""
高亮工具模块
提供文本匹配高亮和OCR行处理功能
移植自原项目 scripts/07_generate_report.py
"""
from difflib import SequenceMatcher
from html import escape
from typing import List, Tuple, Optional


def find_matching_spans(source_text: str, target_text: str, min_length: int = 3) -> Tuple[List[Tuple[int, int]], List[Tuple[int, int]]]:
    """
    找出两段文本中匹配的子串

    Args:
        source_text: 源文本
        target_text: 目标文本
        min_length: 最小匹配长度

    Returns:
        (source_spans, target_spans): 源文本和目标文本中匹配区间的列表
    """
    matcher = SequenceMatcher(None, source_text, target_text)
    matching_blocks = matcher.get_matching_blocks()

    source_spans = []
    target_spans = []

    for block in matching_blocks:
        if block.size >= min_length:
            source_spans.append((block.a, block.a + block.size))
            target_spans.append((block.b, block.b + block.size))

    return source_spans, target_spans


def find_matching_line_indices(lines: List[str], target_text: str, min_common_chars: int = 3) -> List[Tuple[int, str, int]]:
    """
    找出target_text对应的OCR行号

    Args:
        lines: OCR文本行列表
        target_text: 目标文本
        min_common_chars: 最小公共字符数

    Returns:
        匹配行列表，每项为 (行索引, 行文本, 匹配分数)
    """
    if not lines or not target_text:
        return []

    target_chars = target_text.replace('\n', '').replace(' ', '')
    if len(target_chars) < min_common_chars:
        return []

    line_scores = []
    for i, line in enumerate(lines):
        if not line.strip():
            line_scores.append(0)
            continue

        common_count = 0
        target_remaining = list(target_chars)
        for char in line:
            if char in target_remaining:
                common_count += 1
                target_remaining.remove(char)

        line_scores.append(common_count)

    matching_lines = []
    for i, (score, line) in enumerate(zip(line_scores, lines)):
        if score >= min_common_chars and line.strip():
            matching_lines.append((i, line, score))

    return matching_lines


def highlight_text(text: str, spans: List[Tuple[int, int]], max_length: int = 150) -> str:
    """
    在指定位置添加高亮标签

    Args:
        text: 原始文本
        spans: 需要高亮的区间列表 [(start, end), ...]
        max_length: 最大显示长度

    Returns:
        带高亮标签的HTML文本
    """
    if not spans:
        return escape(text[:max_length]) + ('...' if len(text) > max_length else '')

    # 合并重叠区间
    merged = []
    for start, end in sorted(spans):
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))

    result_parts = []
    last_end = 0
    total_len = 0

    for start, end in merged:
        if start > last_end:
            non_highlight = text[last_end:start]
            if total_len + len(non_highlight) > max_length:
                remaining = max_length - total_len
                if remaining > 0:
                    result_parts.append(escape(non_highlight[:remaining]))
                result_parts.append('...')
                return ''.join(result_parts)
            result_parts.append(escape(non_highlight))
            total_len += len(non_highlight)

        highlight = text[start:end]
        if total_len + len(highlight) > max_length:
            remaining = max_length - total_len
            if remaining > 0:
                result_parts.append(f'<mark>{escape(highlight[:remaining])}</mark>')
            result_parts.append('...')
            return ''.join(result_parts)
        result_parts.append(f'<mark>{escape(highlight)}</mark>')
        total_len += len(highlight)
        last_end = end

    if last_end < len(text):
        remaining_text = text[last_end:]
        if total_len + len(remaining_text) > max_length:
            remaining = max_length - total_len
            if remaining > 0:
                result_parts.append(escape(remaining_text[:remaining]))
            result_parts.append('...')
        else:
            result_parts.append(escape(remaining_text))

    return ''.join(result_parts)


def highlight_single_line(text: str, spans: List[Tuple[int, int]]) -> str:
    """
    对单行文本进行高亮

    Args:
        text: 单行文本
        spans: 需要高亮的区间列表

    Returns:
        带高亮标签的HTML文本
    """
    if not spans:
        return escape(text)

    # 合并重叠区间
    merged = []
    for start, end in sorted(spans):
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))

    result_parts = []
    last_end = 0

    for start, end in merged:
        if start > last_end:
            result_parts.append(escape(text[last_end:start]))
        result_parts.append(f'<mark>{escape(text[start:end])}</mark>')
        last_end = end

    if last_end < len(text):
        result_parts.append(escape(text[last_end:]))

    return ''.join(result_parts)


def highlight_text_by_lines(text: str, spans: List[Tuple[int, int]]) -> str:
    """
    逐行高亮文本，保留行结构

    Args:
        text: 多行文本
        spans: 需要高亮的区间列表（基于整个文本的偏移）

    Returns:
        带行号和高亮的HTML
    """
    lines = text.split('\n')
    result_lines = []
    char_offset = 0

    for line_num, line in enumerate(lines, 1):
        line_start = char_offset
        line_end = char_offset + len(line)

        # 找出当前行内的高亮区间
        line_spans = []
        for span_start, span_end in spans:
            if span_end > line_start and span_start < line_end:
                rel_start = max(0, span_start - line_start)
                rel_end = min(len(line), span_end - line_start)
                if rel_end > rel_start:
                    line_spans.append((rel_start, rel_end))

        if line_spans:
            highlighted_line = highlight_single_line(line, line_spans)
        else:
            highlighted_line = escape(line)

        result_lines.append(f'<div class="ocr-line"><span class="line-num">{line_num}</span>{highlighted_line}</div>')
        char_offset = line_end + 1  # +1 for newline

    return '\n'.join(result_lines)


def highlight_line_with_sequence_matcher(line: str, target_text: str, min_match_length: int = 3) -> str:
    """
    使用SequenceMatcher对单行文本进行高亮，只高亮连续匹配的子串

    Args:
        line: 单行OCR文本
        target_text: 目标文本
        min_match_length: 最小匹配长度

    Returns:
        带高亮标签的HTML文本
    """
    if not line or not target_text:
        return escape(line)

    # 使用SequenceMatcher找出连续匹配区间
    matcher = SequenceMatcher(None, line, target_text)
    matching_blocks = matcher.get_matching_blocks()

    # 收集需要高亮的区间（在line中的位置）
    spans = []
    for block in matching_blocks:
        if block.size >= min_match_length:
            spans.append((block.a, block.a + block.size))

    if not spans:
        return escape(line)

    # 合并重叠区间
    merged = []
    for start, end in sorted(spans):
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))

    # 生成带高亮的HTML
    result_parts = []
    last_end = 0

    for start, end in merged:
        if start > last_end:
            result_parts.append(escape(line[last_end:start]))
        result_parts.append(f'<mark>{escape(line[start:end])}</mark>')
        last_end = end

    if last_end < len(line):
        result_parts.append(escape(line[last_end:]))

    return ''.join(result_parts)


def highlight_ocr_lines_with_target(lines: List[str], target_text: str, max_lines: int = 15, min_match_length: int = 3) -> str:
    """
    将OCR行与target_text对比，生成带高亮的HTML
    使用SequenceMatcher进行连续子串匹配，避免字符集方法导致的误高亮

    Args:
        lines: OCR文本行列表
        target_text: 目标文本
        max_lines: 最大显示行数
        min_match_length: 最小匹配长度（用于过滤短匹配）

    Returns:
        带行号和高亮的HTML
    """
    if not lines:
        return f'<div class="ocr-line"><span class="line-num">-</span>{escape(target_text[:200])}</div>'

    matching_info = find_matching_line_indices(lines, target_text)

    if not matching_info:
        return highlight_text_by_lines(target_text, [])

    matching_indices = [info[0] for info in matching_info]
    min_idx = max(0, min(matching_indices) - 1)
    max_idx = min(len(lines), max(matching_indices) + 2)

    # 如果显示范围太大，只显示匹配行及其上下文
    if max_idx - min_idx > max_lines:
        display_indices = set()
        for idx in matching_indices:
            display_indices.add(max(0, idx - 1))
            display_indices.add(idx)
            display_indices.add(min(len(lines) - 1, idx + 1))
        display_indices = sorted(display_indices)
    else:
        display_indices = range(min_idx, max_idx)

    result_lines = []
    prev_idx = None

    for idx in display_indices:
        # 添加省略号表示跳过的行
        if prev_idx is not None and idx > prev_idx + 1:
            result_lines.append('<div class="ocr-line ellipsis"><span class="line-num"></span>...</div>')

        line = lines[idx]
        line_num = idx + 1
        is_matching = idx in matching_indices

        if is_matching:
            # 使用SequenceMatcher对匹配行进行连续子串高亮
            highlighted_line = highlight_line_with_sequence_matcher(line, target_text, min_match_length)
            css_class = 'ocr-line matching'
        else:
            highlighted_line = escape(line)
            css_class = 'ocr-line'

        result_lines.append(
            f'<div class="{css_class}"><span class="line-num">{line_num}</span>{highlighted_line}</div>'
        )
        prev_idx = idx

    return '\n'.join(result_lines)


def calculate_match_length(source_text: str, target_text: str, min_length: int = 3) -> int:
    """
    计算匹配的总字符数

    Args:
        source_text: 源文本
        target_text: 目标文本
        min_length: 最小匹配块长度

    Returns:
        匹配字符总数
    """
    matcher = SequenceMatcher(None, source_text, target_text)
    matching_blocks = matcher.get_matching_blocks()

    total_match_chars = 0
    for block in matching_blocks:
        if block.size >= min_length:
            total_match_chars += block.size

    return total_match_chars

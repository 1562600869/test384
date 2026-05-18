"""Google风格文档字符串解析器"""

import re
from typing import Optional, List, Tuple
from .doctree import Docstring


class GoogleDocstringParser:
    """解析Google风格的文档字符串"""

    SECTION_PATTERNS = {
        'args': re.compile(r'^(Args|Arguments|Parameters)\s*:\s*$', re.IGNORECASE),
        'returns': re.compile(r'^(Returns|Return)\s*:\s*$', re.IGNORECASE),
        'raises': re.compile(r'^(Raises|Exceptions)\s*:\s*$', re.IGNORECASE),
        'examples': re.compile(r'^(Examples|Example)\s*:\s*$', re.IGNORECASE),
        'note': re.compile(r'^(Note|Notes)\s*:\s*$', re.IGNORECASE),
    }

    ARG_PATTERN = re.compile(r'^(\w+)\s*(?:\(([^)]+)\))?\s*:\s*(.*)$')

    RAISE_PATTERN = re.compile(r'^(\w+)\s*:\s*(.*)$')

    def __init__(self):
        self.docstring = Docstring()

    def parse(self, docstring: Optional[str]) -> Optional[Docstring]:
        """解析文档字符串"""
        if not docstring:
            return None

        lines = self._clean_docstring(docstring)
        if not lines:
            return Docstring()

        result = Docstring()
        current_section = 'summary'
        current_param = None
        param_lines = []
        args_indent0 = None

        for line in lines:
            section = self._detect_section(line)

            if section:
                if current_section == 'summary' and result.summary is None:
                    result.summary = self._merge_lines(lines[:lines.index(line)])

                if current_section == 'args' and current_param:
                    result.params[current_param] = self._merge_lines(param_lines)
                    current_param = None
                    param_lines = []
                    args_indent0 = None

                current_section = section
                continue

            if current_section == 'summary':
                if result.summary is None and line.strip():
                    result.summary = line.strip()
                elif line.strip():
                    if result.description is None:
                        result.description = ''
                    result.description += line.strip() + ' '

            elif current_section == 'args':
                stripped_line = line.strip()
                if not stripped_line:
                    continue

                current_indent = len(line) - len(line.lstrip())

                if args_indent0 is None:
                    arg_match = self.ARG_PATTERN.match(stripped_line)
                    if arg_match:
                        args_indent0 = current_indent
                        current_param = arg_match.group(1)
                        param_lines = [arg_match.group(3)] if arg_match.group(3) else []
                else:
                    arg_match = self.ARG_PATTERN.match(stripped_line)
                    if arg_match and current_indent == args_indent0:
                        if current_param:
                            result.params[current_param] = self._merge_lines(param_lines)
                        current_param = arg_match.group(1)
                        param_lines = [arg_match.group(3)] if arg_match.group(3) else []
                    elif current_param and current_indent > args_indent0:
                        param_lines.append(stripped_line)

            elif current_section == 'returns':
                if line.strip():
                    if result.returns is None:
                        result.returns = ''
                    result.returns += line.strip() + ' '

            elif current_section == 'raises':
                stripped_line = line.strip()
                raise_match = self.RAISE_PATTERN.match(stripped_line)
                if raise_match:
                    result.raises[raise_match.group(1)] = raise_match.group(2)
                elif result.raises and stripped_line:
                    last_exc = list(result.raises.keys())[-1]
                    result.raises[last_exc] += ' ' + stripped_line

            elif current_section == 'examples':
                if line.strip():
                    result.examples.append(line)

        if current_section == 'args' and current_param:
            result.params[current_param] = self._merge_lines(param_lines)

        if result.description:
            result.description = result.description.strip()
        if result.returns:
            result.returns = result.returns.strip()

        return result

    def _clean_docstring(self, docstring: str) -> List[str]:
        """清理文档字符串，保留相对缩进"""
        lines = docstring.split('\n')

        if not lines:
            return []

        min_indent = float('inf')
        for line in lines[1:]:
            stripped = line.lstrip()
            if stripped:
                indent = len(line) - len(stripped)
                min_indent = min(min_indent, indent)

        if min_indent == float('inf'):
            min_indent = 0

        cleaned = []
        for i, line in enumerate(lines):
            if i == 0:
                cleaned.append(line.strip())
            else:
                if len(line) >= min_indent:
                    cleaned.append(line[min_indent:].rstrip())
                else:
                    cleaned.append(line.rstrip())

        while cleaned and not cleaned[0]:
            cleaned.pop(0)
        while cleaned and not cleaned[-1]:
            cleaned.pop()

        return cleaned

    def _detect_section(self, line: str) -> Optional[str]:
        """检测是否为节标题"""
        for section_name, pattern in self.SECTION_PATTERNS.items():
            if pattern.match(line.strip()):
                return section_name
        return None

    def _merge_lines(self, lines: list) -> str:
        """合并多行文本"""
        return ' '.join(line.strip() for line in lines if line.strip())


def parse_docstring(docstring: Optional[str]) -> Optional[Docstring]:
    """便捷函数：解析文档字符串"""
    parser = GoogleDocstringParser()
    return parser.parse(docstring)

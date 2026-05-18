"""Python语法高亮器 - 使用tokenize模块实现"""

import tokenize
import io
import re
from typing import List, Tuple, Set


class PythonSyntaxHighlighter:
    """Python代码语法高亮器"""

    KEYWORDS = {
        'False', 'None', 'True', 'and', 'as', 'assert', 'async', 'await',
        'break', 'class', 'continue', 'def', 'del', 'elif', 'else', 'except',
        'finally', 'for', 'from', 'global', 'if', 'import', 'in', 'is',
        'lambda', 'nonlocal', 'not', 'or', 'pass', 'raise', 'return', 'try',
        'while', 'with', 'yield', 'match', 'case'
    }

    BUILTINS = {
        'abs', 'all', 'any', 'ascii', 'bin', 'bool', 'breakpoint', 'bytearray',
        'bytes', 'callable', 'chr', 'classmethod', 'compile', 'complex',
        'copyright', 'credits', 'delattr', 'dict', 'dir', 'divmod',
        'enumerate', 'eval', 'exec', 'exit', 'filter', 'float', 'format',
        'frozenset', 'getattr', 'globals', 'hasattr', 'hash', 'help', 'hex',
        'id', 'input', 'int', 'isinstance', 'issubclass', 'iter', 'len',
        'license', 'list', 'locals', 'map', 'max', 'memoryview', 'min',
        'next', 'object', 'oct', 'open', 'ord', 'pow', 'print', 'property',
        'quit', 'range', 'repr', 'reversed', 'round', 'set', 'setattr',
        'slice', 'sorted', 'staticmethod', 'str', 'sum', 'super', 'tuple',
        'type', 'vars', 'zip', '__import__'
    }

    EXCEPTIONS = {
        'Exception', 'BaseException', 'ArithmeticError', 'BufferError',
        'LookupError', 'AssertionError', 'AttributeError', 'EOFError',
        'FloatingPointError', 'GeneratorExit', 'ImportError', 'ModuleNotFoundError',
        'IndexError', 'KeyError', 'KeyboardInterrupt', 'MemoryError',
        'NameError', 'NotImplementedError', 'OSError', 'OverflowError',
        'RecursionError', 'ReferenceError', 'RuntimeError', 'StopAsyncIteration',
        'StopIteration', 'SyntaxError', 'IndentationError', 'TabError',
        'SystemError', 'SystemExit', 'TypeError', 'UnboundLocalError',
        'UnicodeError', 'UnicodeEncodeError', 'UnicodeDecodeError',
        'UnicodeTranslateError', 'ValueError', 'ZeroDivisionError',
        'Warning', 'DeprecationWarning', 'PendingDeprecationWarning',
        'RuntimeWarning', 'SyntaxWarning', 'UserWarning', 'FutureWarning',
        'ImportWarning', 'UnicodeWarning', 'BytesWarning', 'ResourceWarning'
    }

    CSS_CLASSES = {
        'keyword': 'kw',
        'string': 'str',
        'number': 'num',
        'comment': 'com',
        'function': 'func',
        'class': 'cls',
        'builtin': 'built',
        'exception': 'exc',
        'operator': 'op',
        'punctuation': 'punct',
        'decorator': 'dec',
        'identifier': 'id',
        'whitespace': 'ws',
        'newline': 'nl',
    }

    def __init__(self):
        self.line_numbers = True

    def _find_triple_quote_lines(self, code: str) -> Set[int]:
        """扫描代码，标记三引号字符串的行范围"""
        lines = code.split('\n')
        triple_quote_lines = set()

        in_triple_quote = False
        triple_quote_start = None
        current_quote_type = None

        for i, line in enumerate(lines, 1):
            stripped = line.strip()

            if in_triple_quote:
                triple_quote_lines.add(i)
                if current_quote_type and current_quote_type in line:
                    in_triple_quote = False
                    triple_quote_start = None
                    current_quote_type = None
                continue

            patterns = [
                (r'""".*"""', None),
                (r"'''.*'''", None),
                (r'""".*', '"""'),
                (r"'''.*", "'''"),
            ]

            found_quote = False
            for pattern, quote_type in patterns:
                if re.search(pattern, stripped):
                    if quote_type:
                        in_triple_quote = True
                        triple_quote_start = i
                        current_quote_type = quote_type
                        triple_quote_lines.add(i)
                    found_quote = True
                    break

            if found_quote and not in_triple_quote:
                triple_quote_lines.add(i)

        return triple_quote_lines

    def highlight(self, code: str) -> str:
        """高亮Python代码，返回带HTML标签的字符串"""
        lines = self._highlight_lines(code)
        return '\n'.join(lines)

    def _highlight_lines(self, code: str) -> List[str]:
        """逐行高亮代码"""
        triple_quote_lines = self._find_triple_quote_lines(code)
        code_lines = code.split('\n')

        try:
            tokens = list(tokenize.tokenize(io.BytesIO(code.encode('utf-8')).readline))
        except (tokenize.TokenizeError, SyntaxError):
            return [self._escape_html(code)]

        highlighted = []
        current_line = 1
        line_content = []
        prev_tok = None
        line_tokens = []

        for tok in tokens:
            tok_type, tok_string, start, end, line_text = tok

            if tok_type == tokenize.ENCODING:
                continue

            if start[0] > current_line:
                while current_line < start[0]:
                    highlighted.append(self._process_line(
                        current_line, line_tokens, code_lines, triple_quote_lines
                    ))
                    line_tokens = []
                    current_line += 1

            if tok_type == tokenize.NEWLINE or tok_type == tokenize.NL:
                line_tokens.append((tok_type, tok_string, prev_tok))
                highlighted.append(self._process_line(
                    current_line, line_tokens, code_lines, triple_quote_lines
                ))
                line_tokens = []
                current_line = start[0]
                prev_tok = None
                continue

            if tok_type == tokenize.INDENT or tok_type == tokenize.DEDENT:
                prev_tok = tok
                continue

            line_tokens.append((tok_type, tok_string, prev_tok))
            prev_tok = tok

        if line_tokens:
            highlighted.append(self._process_line(
                current_line, line_tokens, code_lines, triple_quote_lines
            ))

        return highlighted

    def _process_line(self, line_num: int, tokens: List[Tuple], code_lines: List[str], triple_quote_lines: Set[int]) -> str:
        """处理单行代码，如果在三引号范围内则直接标记为字符串"""
        if line_num in triple_quote_lines:
            line_text = code_lines[line_num - 1] if line_num - 1 < len(code_lines) else ''
            return self._wrap_token(line_text, 'string')

        line_content = []
        for tok_type, tok_string, prev_tok in tokens:
            if tok_type == tokenize.NEWLINE or tok_type == tokenize.NL:
                line_content.append(self._wrap_token(tok_string, 'newline'))
            else:
                css_class = self._classify_token(tok_type, tok_string, prev_tok)
                line_content.append(self._wrap_token(tok_string, css_class))

        return ''.join(line_content)

    def _classify_token(self, tok_type: int, tok_string: str, prev_tok) -> str:
        """分类token并返回CSS类名"""
        if tok_type == tokenize.STRING:
            return 'string'
        elif tok_type == tokenize.NUMBER:
            return 'number'
        elif tok_type == tokenize.COMMENT:
            return 'comment'
        elif tok_type == tokenize.OP:
            if tok_string == '@':
                return 'decorator'
            return 'operator'
        elif tok_type == tokenize.NAME:
            if tok_string in self.KEYWORDS:
                return 'keyword'
            elif tok_string in self.BUILTINS:
                return 'builtin'
            elif tok_string in self.EXCEPTIONS:
                return 'exception'
            elif prev_tok and prev_tok.type == tokenize.NAME and prev_tok.string in ('class',):
                return 'class'
            elif prev_tok and prev_tok.type == tokenize.NAME and prev_tok.string in ('def',):
                return 'function'
            elif prev_tok and prev_tok.type == tokenize.OP and prev_tok.string == '@':
                return 'decorator'
            return 'identifier'
        elif tok_type == tokenize.NEWLINE or tok_type == tokenize.NL:
            return 'newline'
        else:
            return 'identifier'

    def _wrap_token(self, text: str, css_class: str) -> str:
        """将token用HTML span包裹"""
        if css_class == 'whitespace' or css_class == 'newline':
            return self._escape_html(text)
        escaped = self._escape_html(text)
        return f'<span class="{self.CSS_CLASSES.get(css_class, "")}">{escaped}</span>'

    def _escape_html(self, text: str) -> str:
        """转义HTML特殊字符"""
        return (text.replace('&', '&amp;')
                .replace('<', '&lt;')
                .replace('>', '&gt;')
                .replace('"', '&quot;'))

    def highlight_to_html(self, code: str, show_line_numbers: bool = True) -> str:
        """生成完整的高亮HTML代码块"""
        lines = self._highlight_lines(code)

        html_parts = ['<div class="code-block">']
        html_parts.append('<pre class="code">')

        for i, line in enumerate(lines, 1):
            if show_line_numbers:
                html_parts.append(f'<span class="line-number">{i:4d}</span>  {line}')
            else:
                html_parts.append(line)

        html_parts.append('</pre>')
        html_parts.append('</div>')

        return '\n'.join(html_parts)


def highlight_code(code: str, show_line_numbers: bool = True) -> str:
    """便捷函数：高亮Python代码"""
    highlighter = PythonSyntaxHighlighter()
    return highlighter.highlight_to_html(code, show_line_numbers)

#!/usr/bin/env python3
"""测试修改后的功能"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from docgen.parser import PythonParser
from docgen.docstring_parser import GoogleDocstringParser
from docgen.syntax_highlighter import PythonSyntaxHighlighter


def test_ast_attribute_support():
    """测试ast.Attribute支持"""
    print("测试1: ast.Attribute支持")
    code = '''
class MyClass(module.submodule.BaseClass):
    pass
'''
    import ast
    tree = ast.parse(code)
    parser = PythonParser('.')

    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            for base in node.bases:
                name = parser._get_name(base)
                print(f"  基类名: {name}")
                assert name == 'module.submodule.BaseClass', f"期望 'module.submodule.BaseClass', 得到 '{name}'"
    print("  ✓ 通过")


def test_indent_aware_args_parsing():
    """测试缩进感知的Args解析"""
    print("\n测试2: 缩进感知Args解析")
    docstring = '''函数描述

Args:
    param1: 第一个参数
        这是第一行续行
        这是第二行续行
    param2: 第二个参数
        只有一行续行
    param3: 第三个参数
'''
    parser = GoogleDocstringParser()
    result = parser.parse(docstring)

    print(f"  param1: {result.params.get('param1')}")
    print(f"  param2: {result.params.get('param2')}")
    print(f"  param3: {result.params.get('param3')}")

    assert '第一个参数' in result.params.get('param1', '')
    assert '第一行续行' in result.params.get('param1', '')
    assert '第二行续行' in result.params.get('param1', '')
    assert '第二个参数' in result.params.get('param2', '')
    assert '第三个参数' in result.params.get('param3', '')
    print("  ✓ 通过")


def test_triple_quote_highlighting():
    """测试三引号字符串高亮"""
    print("\n测试3: 三引号字符串高亮")
    code = '''# 普通注释
x = 1
"""这是一个
多行字符串
包含关键字 class def
"""
y = 2
'''
    highlighter = PythonSyntaxHighlighter()
    triple_lines = highlighter._find_triple_quote_lines(code)
    print(f"  三引号行: {sorted(triple_lines)}")

    assert 3 in triple_lines, "第3行应该在三引号范围内"
    assert 4 in triple_lines, "第4行应该在三引号范围内"
    assert 5 in triple_lines, "第5行应该在三引号范围内"
    assert 6 in triple_lines, "第6行应该在三引号范围内"
    assert 1 not in triple_lines, "第1行不应该在三引号范围内"
    assert 2 not in triple_lines, "第2行不应该在三引号范围内"
    assert 7 not in triple_lines, "第7行不应该在三引号范围内"
    print("  ✓ 通过")


def test_single_line_triple_quote():
    """测试单行三引号字符串"""
    print("\n测试4: 单行三引号字符串")
    code = '''x = """单行三引号"""
y = 1
'''
    highlighter = PythonSyntaxHighlighter()
    triple_lines = highlighter._find_triple_quote_lines(code)
    print(f"  三引号行: {sorted(triple_lines)}")
    assert 1 in triple_lines, "第1行应该在三引号范围内"
    assert 2 not in triple_lines, "第2行不应该在三引号范围内"
    print("  ✓ 通过")


def test_mixed_quotes():
    """测试混合引号"""
    print("\n测试5: 混合引号")
    code = 'x = "普通字符串"\ny = """三引号字符串"""\nz = \'单引号\'\n'
    highlighter = PythonSyntaxHighlighter()
    triple_lines = highlighter._find_triple_quote_lines(code)
    print(f"  三引号行: {sorted(triple_lines)}")
    assert 2 in triple_lines, "第2行应该在三引号范围内"
    assert 1 not in triple_lines, "第1行不应该在三引号范围内"
    assert 3 not in triple_lines, "第3行不应该在三引号范围内"
    print("  ✓ 通过")


if __name__ == '__main__':
    print("=" * 50)
    print("运行修改功能测试")
    print("=" * 50)

    test_ast_attribute_support()
    test_indent_aware_args_parsing()
    test_triple_quote_highlighting()
    test_single_line_triple_quote()
    test_mixed_quotes()

    print("\n" + "=" * 50)
    print("所有测试通过!")
    print("=" * 50)

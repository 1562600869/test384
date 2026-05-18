#!/usr/bin/env python3
"""Python项目文档生成器 - 从源码注释生成HTML文档

使用方法:
    python docgen.py --src ./mypackage --out ./docs
"""

import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from docgen.parser import parse_project
from docgen.html_generator import generate_html


def main():
    parser = argparse.ArgumentParser(
        description='Python项目文档生成器 - 从源码注释生成HTML文档'
    )
    parser.add_argument(
        '--src',
        required=True,
        help='要解析的Python包/模块路径'
    )
    parser.add_argument(
        '--out',
        required=True,
        help='HTML文档输出目录'
    )

    args = parser.parse_args()

    src_path = os.path.abspath(args.src)
    out_path = os.path.abspath(args.out)

    if not os.path.exists(src_path):
        print(f"错误: 源路径不存在: {src_path}")
        sys.exit(1)

    print(f"正在解析项目: {src_path}")
    project = parse_project(src_path)

    print(f"发现 {len(project.modules)} 个模块, "
          f"{len(project.all_classes)} 个类, "
          f"{len(project.all_functions)} 个函数")

    print(f"正在生成HTML文档到: {out_path}")
    generate_html(project, out_path)

    print("文档生成完成!")
    print(f"首页: {os.path.join(out_path, 'index.html')}")


if __name__ == '__main__':
    main()

"""HTML生成器 - 将解析后的文档树转换为HTML"""

import os
import json
from typing import Dict, List, Optional
from .doctree import (
    ProjectDoc, ModuleDoc, ClassDoc, FunctionDoc,
    Parameter, ClassVariable, ModuleConstant, Docstring
)
from .templates import get_base_template, get_sidebar_html, get_breadcrumb
from .syntax_highlighter import highlight_code


class HTMLGenerator:
    """HTML文档生成器"""

    def __init__(self, project: ProjectDoc, output_dir: str):
        self.project = project
        self.output_dir = os.path.abspath(output_dir)
        self.all_types = self._collect_all_types()

    def _collect_all_types(self) -> Dict[str, str]:
        """收集所有已知类型，用于交叉引用"""
        types = {}
        for module in self.project.modules:
            for cls in module.classes:
                types[cls.qualname] = f"{module.name}.html#{cls.name}"
                types[cls.name] = f"{module.name}.html#{cls.name}"
        return types

    def _resolve_xref(self, type_str: str) -> str:
        """解析类型引用，生成可点击的超链接"""
        if not type_str:
            return ""

        simple_type = type_str.strip()
        if simple_type in self.all_types:
            return f'<a href="{self.all_types[simple_type]}" class="xref-link">{simple_type}</a>'

        for known_type, url in self.all_types.items():
            if known_type in type_str:
                return type_str.replace(
                    known_type,
                    f'<a href="{url}" class="xref-link">{known_type}</a>'
                )

        return f'<span class="param-type">{type_str}</span>'

    def generate(self):
        """生成所有HTML文档"""
        os.makedirs(self.output_dir, exist_ok=True)

        self._generate_index_page()
        self._generate_module_pages()
        self._generate_search_index()

    def _generate_index_page(self):
        """生成项目首页"""
        sidebar_html = get_sidebar_html(self.project.name, self.project.modules)

        content_parts = [
            f'<h1 class="section-title">{self.project.name} API 文档</h1>',
            '<div class="docstring">',
            f'<p class="docstring-summary">自动生成的API文档，共 {len(self.project.modules)} 个模块</p>',
            '</div>'
        ]

        content_parts.append('<h2 class="section-title">模块索引</h2>')
        content_parts.append('<div class="index-grid">')

        for module in sorted(self.project.modules, key=lambda m: m.qualname):
            content_parts.append('<div class="index-card">')
            content_parts.append(f'<h3><a href="{module.name}.html">{module.qualname}</a></h3>')
            if module.docstring and module.docstring.summary:
                content_parts.append(f'<p style="color: #555; font-size: 0.9em;">{module.docstring.summary}</p>')
            content_parts.append(f'<p style="color: #7f8c8d; font-size: 0.85em; margin-top: 10px;">')
            content_parts.append(f'{len(module.classes)} 个类 · {len(module.functions)} 个函数 · {len(module.constants)} 个常量')
            content_parts.append('</p>')
            content_parts.append('</div>')

        content_parts.append('</div>')

        content_html = '\n'.join(content_parts)
        html = get_base_template(
            title="首页",
            project_name=self.project.name,
            sidebar_html=sidebar_html,
            content_html=content_html
        )

        with open(os.path.join(self.output_dir, 'index.html'), 'w', encoding='utf-8') as f:
            f.write(html)

    def _generate_module_pages(self):
        """为每个模块生成HTML页面"""
        for module in self.project.modules:
            self._generate_single_module_page(module)

    def _generate_single_module_page(self, module: ModuleDoc):
        """生成单个模块的HTML页面"""
        sidebar_html = get_sidebar_html(
            self.project.name,
            self.project.modules,
            current_module=module.qualname
        )

        breadcrumb = get_breadcrumb([module.qualname])

        content_parts = []

        content_parts.append('<div class="module-header">')
        content_parts.append(f'<h1>{module.qualname}</h1>')
        rel_path = os.path.relpath(module.filepath, self.project.root_path)
        content_parts.append(f'<p class="source-link">源文件: {rel_path}</p>')
        content_parts.append('</div>')

        if module.docstring:
            content_parts.append(self._render_docstring(module.docstring))

        if module.submodules:
            content_parts.append('<h2 class="section-title">子模块</h2>')
            content_parts.append('<ul class="submodules-list">')
            for submod_name in sorted(module.submodules):
                submod = self.project.module_map.get(submod_name)
                if submod:
                    content_parts.append(f'<li><a href="{submod.name}.html">{submod_name}</a></li>')
            content_parts.append('</ul>')

        if module.constants:
            content_parts.append('<h2 class="section-title">模块常量</h2>')
            content_parts.append(self._render_constants(module.constants))

        if module.classes:
            content_parts.append('<h2 class="section-title">类</h2>')
            for cls in module.classes:
                content_parts.append(self._render_class(cls))

        if module.functions:
            content_parts.append('<h2 class="section-title">函数</h2>')
            for func in module.functions:
                content_parts.append(self._render_function(func))

        content_parts.append('<h2 class="section-title">源代码</h2>')
        content_parts.append('<div class="source-view">')
        content_parts.append(highlight_code(module.source_code))
        content_parts.append('</div>')

        content_html = '\n'.join(content_parts)
        html = get_base_template(
            title=module.qualname,
            project_name=self.project.name,
            sidebar_html=sidebar_html,
            content_html=content_html,
            breadcrumb=breadcrumb
        )

        output_file = os.path.join(self.output_dir, f'{module.name}.html')
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html)

    def _render_docstring(self, docstring: Optional[Docstring]) -> str:
        """渲染文档字符串"""
        if not docstring:
            return ''

        parts = ['<div class="docstring">']

        if docstring.summary:
            parts.append(f'<p class="docstring-summary">{docstring.summary}</p>')

        if docstring.description:
            parts.append(f'<p class="docstring-description">{docstring.description}</p>')

        parts.append('</div>')
        return '\n'.join(parts)

    def _render_constants(self, constants: List[ModuleConstant]) -> str:
        """渲染模块常量"""
        parts = ['<div class="constants-list">']

        for const in constants:
            parts.append('<div class="constant-item">')
            parts.append(f'<div class="constant-name">{const.name}</div>')
            if const.type_annotation:
                parts.append(f'<div class="constant-type">{self._resolve_xref(const.type_annotation)}</div>')
            if const.value:
                parts.append(f'<div class="constant-value">= {const.value}</div>')
            parts.append('</div>')

        parts.append('</div>')
        return '\n'.join(parts)

    def _render_class(self, cls: ClassDoc) -> str:
        """渲染类定义"""
        kind = 'exception' if cls.is_exception else 'class'

        parts = [f'<div class="class-card" id="{cls.name}">']

        parts.append('<div class="card-header">')
        parts.append(f'<span class="card-title">class <strong>{cls.name}</strong>')
        if cls.bases:
            bases_str = ', '.join(self._resolve_xref(b) for b in cls.bases)
            parts.append(f'({bases_str})')
        parts.append('</span>')
        parts.append(f'<span class="card-kind {kind}">{kind}</span>')
        parts.append('</div>')

        parts.append('<div class="card-body">')

        if cls.mro:
            parts.append('<div class="inheritance-chain">')
            parts.append('<span style="color: #7f8c8d;">MRO:</span>')
            for i, base in enumerate(cls.mro):
                if i > 0:
                    parts.append('<span class="inheritance-arrow"> → </span>')
                parts.append(self._resolve_xref(base))
            parts.append('</div>')

        if cls.docstring:
            parts.append(self._render_docstring(cls.docstring))

        if cls.class_variables:
            parts.append('<h3 class="subsection-title">类变量</h3>')
            parts.append(self._render_class_variables(cls.class_variables))

        if cls.methods:
            parts.append('<h3 class="subsection-title">方法</h3>')
            for method in cls.methods:
                parts.append(self._render_function(method, is_method=True))

        parts.append('</div>')
        parts.append('</div>')

        return '\n'.join(parts)

    def _render_class_variables(self, variables: List[ClassVariable]) -> str:
        """渲染类变量"""
        parts = ['<div class="class-vars">']

        for var in variables:
            parts.append('<div class="class-var">')
            parts.append(f'<div class="class-var-name">{var.name}</div>')
            if var.type_annotation:
                parts.append(f'<div class="class-var-type">{self._resolve_xref(var.type_annotation)}</div>')
            if var.value:
                parts.append(f'<div class="class-var-value">= {var.value}</div>')
            parts.append('</div>')

        parts.append('</div>')
        return '\n'.join(parts)

    def _render_function(self, func: FunctionDoc, is_method: bool = False) -> str:
        """渲染函数/方法定义"""
        if is_method:
            kind = 'method'
        else:
            kind = 'function'

        parts = [f'<div class="function-card" id="{func.name}">']

        parts.append('<div class="card-header">')

        title_parts = []

        decorators = []
        if func.is_static:
            decorators.append('@staticmethod')
        if func.is_class:
            decorators.append('@classmethod')
        if func.is_property:
            decorators.append('@property')

        if decorators:
            parts.append(f'<div class="decorators">{"  ".join(decorators)}</div>')

        title_parts.append(f'<span class="card-title">')
        if func.is_async:
            title_parts.append('async ')
        title_parts.append(f'def <strong>{func.name}</strong>(')

        param_strs = []
        for param in func.parameters:
            p_str = param.name
            if param.type_annotation:
                p_str += f': {self._resolve_xref(param.type_annotation)}'
            if param.default_value:
                p_str += f' = {param.default_value}'
            param_strs.append(p_str)

        title_parts.append(', '.join(param_strs))
        title_parts.append(')')

        if func.return_annotation:
            title_parts.append(f' -&gt; {self._resolve_xref(func.return_annotation)}')

        title_parts.append('</span>')
        parts.append(''.join(title_parts))
        parts.append(f'<span class="card-kind {kind}">{kind}</span>')
        parts.append('</div>')

        parts.append('<div class="card-body">')

        if func.docstring:
            parts.append(self._render_docstring(func.docstring))
            parts.append(self._render_detailed_docstring(func))

        parts.append('</div>')
        parts.append('</div>')

        return '\n'.join(parts)

    def _render_detailed_docstring(self, func: FunctionDoc) -> str:
        """渲染详细的文档字符串内容（参数、返回值、异常等）"""
        if not func.docstring:
            return ''

        parts = []

        if func.parameters and func.docstring.params:
            parts.append('<h4 style="margin-top: 15px; color: #2c3e50;">参数</h4>')
            parts.append('<ul class="params-list">')

            for param in func.parameters:
                if param.name.startswith('*'):
                    continue
                parts.append('<li class="param-item">')
                parts.append(f'<span class="param-name">{param.name}</span>')
                if param.type_annotation:
                    parts.append(self._resolve_xref(param.type_annotation))
                if param.default_value:
                    parts.append('<span class="param-optional">[可选]</span>')
                desc = func.docstring.params.get(param.name, '')
                parts.append(f'<span class="param-desc">{desc}</span>')
                parts.append('</li>')

            parts.append('</ul>')

        if func.docstring.returns:
            parts.append('<div class="returns-section">')
            parts.append('<h4 style="color: #2c3e50; margin-bottom: 5px;">返回值</h4>')
            if func.return_annotation:
                parts.append(f'<div class="returns-type">{self._resolve_xref(func.return_annotation)}</div>')
            parts.append(f'<div class="returns-desc">{func.docstring.returns}</div>')
            parts.append('</div>')

        if func.docstring.raises:
            parts.append('<h4 style="margin-top: 15px; color: #2c3e50;">异常</h4>')
            parts.append('<ul class="raises-list">')
            for exc_type, exc_desc in func.docstring.raises.items():
                parts.append('<li class="raise-item">')
                parts.append(f'<span class="raise-type">{self._resolve_xref(exc_type)}</span>')
                parts.append(f'<span class="raise-desc">{exc_desc}</span>')
                parts.append('</li>')
            parts.append('</ul>')

        if func.docstring.examples:
            parts.append('<div class="examples-section">')
            parts.append('<h4 style="color: #2c3e50; margin-bottom: 10px;">示例</h4>')
            for example in func.docstring.examples:
                parts.append(f'<pre style="background: #282c34; color: #abb2bf; padding: 10px; border-radius: 4px; overflow-x: auto;">{example}</pre>')
            parts.append('</div>')

        return '\n'.join(parts)

    def _generate_search_index(self):
        """生成搜索索引JSON文件"""
        index = []

        for module in self.project.modules:
            index.append({
                'type': 'module',
                'name': module.name,
                'qualname': module.qualname,
                'docstring': module.docstring.summary if module.docstring else '',
                'url': f'{module.name}.html'
            })

            for cls in module.classes:
                index.append({
                    'type': 'class',
                    'name': cls.name,
                    'qualname': cls.qualname,
                    'docstring': cls.docstring.summary if cls.docstring else '',
                    'url': f'{module.name}.html#{cls.name}'
                })

                for method in cls.methods:
                    index.append({
                        'type': 'method',
                        'name': method.name,
                        'qualname': method.qualname,
                        'docstring': method.docstring.summary if method.docstring else '',
                        'url': f'{module.name}.html#{method.name}'
                    })

            for func in module.functions:
                index.append({
                    'type': 'function',
                    'name': func.name,
                    'qualname': func.qualname,
                    'docstring': func.docstring.summary if func.docstring else '',
                    'url': f'{module.name}.html#{func.name}'
                })

            for const in module.constants:
                index.append({
                    'type': 'constant',
                    'name': const.name,
                    'qualname': f'{module.qualname}.{const.name}',
                    'docstring': const.description or '',
                    'url': f'{module.name}.html'
                })

        with open(os.path.join(self.output_dir, 'search.json'), 'w', encoding='utf-8') as f:
            json.dump(index, f, ensure_ascii=False, indent=2)


def generate_html(project: ProjectDoc, output_dir: str):
    """便捷函数：生成HTML文档"""
    generator = HTMLGenerator(project, output_dir)
    generator.generate()

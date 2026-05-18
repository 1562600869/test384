"""Python源码解析器 - 使用ast+tokenize解析Python代码"""

import ast
import os
import tokenize
import io
from typing import List, Optional, Dict, Any
from .doctree import (
    ModuleDoc, ClassDoc, FunctionDoc, Parameter,
    ClassVariable, ModuleConstant, ProjectDoc
)
from .docstring_parser import parse_docstring


class PythonParser:
    """Python源码解析器"""

    def __init__(self, root_path: str):
        self.root_path = os.path.abspath(root_path)
        self.project_name = os.path.basename(self.root_path)

    def parse_project(self) -> ProjectDoc:
        """解析整个项目"""
        project = ProjectDoc(name=self.project_name, root_path=self.root_path)

        for root, dirs, files in os.walk(self.root_path):
            for filename in files:
                if filename.endswith('.py'):
                    filepath = os.path.join(root, filename)
                    rel_path = os.path.relpath(filepath, self.root_path)
                    module_name = self._path_to_module_name(rel_path)

                    try:
                        module_doc = self.parse_file(filepath, module_name)
                        project.modules.append(module_doc)
                        project.module_map[module_doc.qualname] = module_doc

                        for cls in module_doc.classes:
                            project.all_classes[cls.qualname] = cls
                        for func in module_doc.functions:
                            project.all_functions[func.qualname] = func
                    except Exception as e:
                        print(f"警告: 解析 {filepath} 失败: {e}")

            for dirname in dirs:
                if dirname.startswith('_') or dirname.startswith('.'):
                    continue
                init_file = os.path.join(root, dirname, '__init__.py')
                if os.path.exists(init_file):
                    rel_path = os.path.relpath(init_file, self.root_path)
                    package_name = self._path_to_module_name(rel_path, is_package=True)
                    try:
                        package_doc = self.parse_file(init_file, package_name, is_package=True)
                        project.modules.append(package_doc)
                        project.module_map[package_doc.qualname] = package_doc
                    except Exception as e:
                        print(f"警告: 解析包 {init_file} 失败: {e}")

        self._build_submodules(project)
        self._build_mro(project)
        return project

    def _build_submodules(self, project: ProjectDoc):
        """构建模块的子模块关系"""
        for module in project.modules:
            parts = module.qualname.split('.')
            if len(parts) > 1:
                parent_name = '.'.join(parts[:-1])
                if parent_name in project.module_map:
                    parent = project.module_map[parent_name]
                    if module.qualname not in parent.submodules:
                        parent.submodules.append(module.qualname)

    def parse_file(self, filepath: str, module_name: str, is_package: bool = False) -> ModuleDoc:
        """解析单个Python文件"""
        with open(filepath, 'r', encoding='utf-8') as f:
            source_code = f.read()

        tree = ast.parse(source_code)

        module = ModuleDoc(
            name=module_name.split('.')[-1],
            qualname=module_name,
            filepath=filepath,
            is_package=is_package,
            source_code=source_code
        )

        module.docstring = parse_docstring(ast.get_docstring(tree))

        self._extract_imports(tree, module)
        self._extract_declarations(tree, module)
        self._extract_top_level_items(tree, module, source_code)

        return module

    def _path_to_module_name(self, rel_path: str, is_package: bool = False) -> str:
        """将文件路径转换为模块名"""
        if rel_path.endswith('/__init__.py'):
            rel_path = rel_path[:-12]
        elif rel_path.endswith('__init__.py'):
            rel_path = rel_path[:-11]
        elif rel_path.endswith('.py'):
            rel_path = rel_path[:-3]

        module_name = rel_path.replace(os.sep, '.').replace('/', '.')
        if module_name.startswith('.'):
            module_name = module_name[1:]
        if not module_name:
            module_name = os.path.basename(self.root_path)
        return module_name

    def _extract_imports(self, tree: ast.AST, module: ModuleDoc):
        """提取导入语句"""
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    module.imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    module.imports.append(node.module)

    def _extract_declarations(self, tree: ast.AST, module: ModuleDoc):
        """提取__all__声明"""
        for node in ast.iter_child_nodes(tree):
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id == '__all__':
                        if isinstance(node.value, (ast.List, ast.Tuple)):
                            for elt in node.value.elts:
                                if isinstance(elt, ast.Constant) and isinstance(elt.value, str):
                                    module.all_declarations.append(elt.value)

    def _extract_top_level_items(self, tree: ast.AST, module: ModuleDoc, source_code: str):
        """提取顶层的函数、类和常量"""
        source_lines = source_code.split('\n')

        for node in ast.iter_child_nodes(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                func_doc = self._parse_function(node, module.qualname, source_lines)
                module.functions.append(func_doc)
            elif isinstance(node, ast.ClassDef):
                class_doc = self._parse_class(node, module.qualname, source_lines)
                module.classes.append(class_doc)
            elif isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id.isupper():
                        const = self._parse_constant(node, target.id, source_lines)
                        if const:
                            module.constants.append(const)
            elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
                if node.target.id.isupper():
                    const = self._parse_annotated_constant(node, node.target.id, source_lines)
                    if const:
                        module.constants.append(const)

    def _parse_function(self, node: ast.FunctionDef, parent_qualname: str, source_lines: List[str]) -> FunctionDoc:
        """解析函数定义"""
        qualname = f"{parent_qualname}.{node.name}"
        func = FunctionDoc(
            name=node.name,
            qualname=qualname,
            is_async=isinstance(node, ast.AsyncFunctionDef),
            is_private=node.name.startswith('_'),
            decorators=[self._node_to_str(decorator) for decorator in node.decorator_list],
            line_start=node.lineno,
            line_end=node.end_lineno or node.lineno
        )

        if node.end_lineno and node.lineno != node.end_lineno:
            func.source_code = '\n'.join(source_lines[node.lineno - 1:node.end_lineno])

        for decorator in node.decorator_list:
            dec_str = self._node_to_str(decorator)
            if 'staticmethod' in dec_str:
                func.is_static = True
            elif 'classmethod' in dec_str:
                func.is_class = True
            elif 'property' in dec_str:
                func.is_property = True

        func.parameters = self._parse_parameters(node.args)

        if node.returns:
            func.return_annotation = self._node_to_str(node.returns)

        func.docstring = parse_docstring(ast.get_docstring(node))

        return func

    def _parse_parameters(self, args: ast.arguments) -> List[Parameter]:
        """解析函数参数"""
        params = []

        posonly_count = len(args.posonlyargs) if hasattr(args, 'posonlyargs') else 0
        all_positional = (getattr(args, 'posonlyargs', []) + args.args)
        defaults = args.defaults
        default_offset = len(all_positional) - len(defaults)

        for i, arg in enumerate(all_positional):
            param = Parameter(name=arg.arg)
            if arg.annotation:
                param.type_annotation = self._node_to_str(arg.annotation)
            if i >= default_offset:
                param.default_value = self._node_to_str(defaults[i - default_offset])
                param.is_optional = True
            params.append(param)

        if args.vararg:
            param = Parameter(name=f"*{args.vararg.arg}")
            if args.vararg.annotation:
                param.type_annotation = self._node_to_str(args.vararg.annotation)
            params.append(param)

        for i, arg in enumerate(args.kwonlyargs):
            param = Parameter(name=arg.arg)
            if arg.annotation:
                param.type_annotation = self._node_to_str(arg.annotation)
            if args.kw_defaults and args.kw_defaults[i]:
                param.default_value = self._node_to_str(args.kw_defaults[i])
                param.is_optional = True
            params.append(param)

        if args.kwarg:
            param = Parameter(name=f"**{args.kwarg.arg}")
            if args.kwarg.annotation:
                param.type_annotation = self._node_to_str(args.kwarg.annotation)
            params.append(param)

        return params

    def _parse_class(self, node: ast.ClassDef, parent_qualname: str, source_lines: List[str]) -> ClassDoc:
        """解析类定义"""
        qualname = f"{parent_qualname}.{node.name}"
        cls = ClassDoc(
            name=node.name,
            qualname=qualname,
            bases=[self._get_name(base) for base in node.bases],
            is_private=node.name.startswith('_'),
            line_start=node.lineno,
            line_end=node.end_lineno or node.lineno
        )

        if node.end_lineno and node.lineno != node.end_lineno:
            cls.source_code = '\n'.join(source_lines[node.lineno - 1:node.end_lineno])

        for base in node.bases:
            base_str = self._node_to_str(base)
            if 'Exception' in base_str or 'Error' in base_str:
                cls.is_exception = True
                break

        cls.docstring = parse_docstring(ast.get_docstring(node))

        for item in node.body:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                method = self._parse_function(item, qualname, source_lines)
                cls.methods.append(method)
            elif isinstance(item, ast.Assign):
                for target in item.targets:
                    if isinstance(target, ast.Name) and not target.id.startswith('_'):
                        var = self._parse_class_variable(item, target.id, source_lines)
                        if var:
                            cls.class_variables.append(var)
            elif isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                if not item.target.id.startswith('_'):
                    var = self._parse_annotated_class_variable(item, item.target.id, source_lines)
                    if var:
                        cls.class_variables.append(var)

        return cls

    def _parse_class_variable(self, node: ast.Assign, name: str, source_lines: List[str]) -> Optional[ClassVariable]:
        """解析类变量"""
        var = ClassVariable(name=name)
        if node.value:
            var.value = self._node_to_str(node.value)
        var.is_private = name.startswith('_')

        for target in node.targets:
            if isinstance(target, ast.Name):
                if hasattr(target, 'annotation') and target.annotation:
                    var.type_annotation = self._node_to_str(target.annotation)
                    var.is_class_var = True

        return var

    def _parse_annotated_class_variable(self, node: ast.AnnAssign, name: str, source_lines: List[str]) -> Optional[ClassVariable]:
        """解析带类型注解的类变量"""
        var = ClassVariable(name=name)
        if node.annotation:
            var.type_annotation = self._node_to_str(node.annotation)
        if node.value:
            var.value = self._node_to_str(node.value)
        var.is_private = name.startswith('_')
        var.is_class_var = True
        return var

    def _parse_constant(self, node: ast.Assign, name: str, source_lines: List[str]) -> Optional[ModuleConstant]:
        """解析模块级常量"""
        const = ModuleConstant(name=name)
        if node.value:
            const.value = self._node_to_str(node.value)
        return const

    def _parse_annotated_constant(self, node: ast.AnnAssign, name: str, source_lines: List[str]) -> Optional[ModuleConstant]:
        """解析带类型注解的模块级常量"""
        const = ModuleConstant(name=name)
        if node.annotation:
            const.type_annotation = self._node_to_str(node.annotation)
        if node.value:
            const.value = self._node_to_str(node.value)
        return const

    def _get_name(self, node: ast.AST) -> str:
        """提取节点的名称，支持ast.Name和ast.Attribute"""
        if isinstance(node, ast.Name):
            return node.id
        elif isinstance(node, ast.Attribute):
            return self._get_name(node.value) + '.' + node.attr
        return self._node_to_str(node)

    def _node_to_str(self, node: ast.AST) -> str:
        """将AST节点转换为字符串"""
        try:
            return ast.unparse(node).strip()
        except (AttributeError, ValueError):
            try:
                return ast.dump(node)
            except:
                return str(node)


    def _build_mro(self, project: ProjectDoc):
        """构建所有类的MRO（方法解析顺序）"""
        for module in project.modules:
            for cls in module.classes:
                cls.mro = self._compute_mro(cls, project)

    def _compute_mro(self, cls: ClassDoc, project: ProjectDoc) -> List[str]:
        """计算单个类的MRO"""
        mro = [cls.qualname]

        for base in cls.bases:
            base_qualname = self._resolve_base_name(base, cls.qualname, project)
            if base_qualname:
                base_cls = project.all_classes.get(base_qualname)
                if base_cls:
                    base_mro = self._compute_mro(base_cls, project)
                    for item in base_mro:
                        if item not in mro:
                            mro.append(item)
                else:
                    if base not in mro:
                        mro.append(base)
            else:
                if base not in mro:
                    mro.append(base)

        if 'object' not in mro:
            mro.append('object')

        return mro

    def _resolve_base_name(self, base_name: str, current_qualname: str, project: ProjectDoc) -> Optional[str]:
        """解析基类名称为完整限定名"""
        base_name = base_name.strip()

        if base_name in project.all_classes:
            return base_name

        parts = current_qualname.split('.')
        for i in range(len(parts), 0, -1):
            candidate = '.'.join(parts[:i]) + '.' + base_name
            if candidate in project.all_classes:
                return candidate

        for module in project.modules:
            candidate = module.qualname + '.' + base_name
            if candidate in project.all_classes:
                return candidate

        return None


def parse_project(root_path: str) -> ProjectDoc:
    """便捷函数：解析整个项目"""
    parser = PythonParser(root_path)
    return parser.parse_project()

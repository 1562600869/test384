"""文档树数据结构 - 表示解析后的Python代码结构"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any


@dataclass
class Parameter:
    """函数/方法参数"""
    name: str
    type_annotation: Optional[str] = None
    default_value: Optional[str] = None
    description: Optional[str] = None
    is_optional: bool = False


@dataclass
class Docstring:
    """解析后的文档字符串"""
    summary: Optional[str] = None
    description: Optional[str] = None
    params: Dict[str, str] = field(default_factory=dict)
    returns: Optional[str] = None
    returns_type: Optional[str] = None
    raises: Dict[str, str] = field(default_factory=dict)
    examples: List[str] = field(default_factory=list)


@dataclass
class FunctionDoc:
    """函数/方法文档"""
    name: str
    qualname: str
    parameters: List[Parameter] = field(default_factory=list)
    return_annotation: Optional[str] = None
    docstring: Optional[Docstring] = None
    is_async: bool = False
    is_static: bool = False
    is_class: bool = False
    is_property: bool = False
    is_private: bool = False
    decorators: List[str] = field(default_factory=list)
    source_code: str = ""
    line_start: int = 0
    line_end: int = 0


@dataclass
class ClassVariable:
    """类变量"""
    name: str
    type_annotation: Optional[str] = None
    value: Optional[str] = None
    description: Optional[str] = None
    is_private: bool = False
    is_class_var: bool = False


@dataclass
class ClassDoc:
    """类文档"""
    name: str
    qualname: str
    bases: List[str] = field(default_factory=list)
    mro: List[str] = field(default_factory=list)
    docstring: Optional[Docstring] = None
    methods: List[FunctionDoc] = field(default_factory=list)
    class_variables: List[ClassVariable] = field(default_factory=list)
    is_private: bool = False
    is_exception: bool = False
    source_code: str = ""
    line_start: int = 0
    line_end: int = 0


@dataclass
class ModuleConstant:
    """模块级常量"""
    name: str
    type_annotation: Optional[str] = None
    value: Optional[str] = None
    description: Optional[str] = None


@dataclass
class ModuleDoc:
    """模块文档"""
    name: str
    qualname: str
    filepath: str
    is_package: bool = False
    docstring: Optional[Docstring] = None
    imports: List[str] = field(default_factory=list)
    functions: List[FunctionDoc] = field(default_factory=list)
    classes: List[ClassDoc] = field(default_factory=list)
    constants: List[ModuleConstant] = field(default_factory=list)
    submodules: List[str] = field(default_factory=list)
    source_code: str = ""
    all_declarations: List[str] = field(default_factory=list)


@dataclass
class ProjectDoc:
    """整个项目的文档"""
    name: str
    root_path: str
    modules: List[ModuleDoc] = field(default_factory=list)
    module_map: Dict[str, ModuleDoc] = field(default_factory=dict)
    all_classes: Dict[str, ClassDoc] = field(default_factory=dict)
    all_functions: Dict[str, FunctionDoc] = field(default_factory=dict)

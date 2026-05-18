"""示例Python包 - 用于测试文档生成器

这个包包含了各种Python代码结构，用于验证文档生成器的功能。
"""

__version__ = "1.0.0"
__author__ = "Test Author"

from .core import BaseClass, Calculator
from .utils import format_number, validate_input
from .exceptions import ValidationError, CalculationError

"""工具函数模块 - 提供各种实用工具函数

这个模块包含了项目中常用的工具函数，如格式化、验证等。
"""

from typing import Union, Optional, List
from .exceptions import ValidationError
from .core import BaseClass


MAX_NUMBER: float = 1e100
"""允许的最大数值"""

MIN_NUMBER: float = -1e100
"""允许的最小数值"""

DEFAULT_PRECISION: int = 2
"""默认的小数精度"""


def format_number(num: Union[int, float], precision: int = DEFAULT_PRECISION) -> str:
    """格式化数字为字符串

    将数字格式化为指定精度的字符串，支持千分位分隔。

    Args:
        num: 要格式化的数字
        precision: 小数位数，默认为2

    Returns:
        格式化后的字符串

    Examples:
        >>> format_number(1234.5678)
        '1,234.57'
        >>> format_number(100, 0)
        '100'
    """
    if precision <= 0:
        return f"{num:,.0f}"
    return f"{num:,.{precision}f}"


def validate_input(value: Union[int, float],
                   min_val: Optional[float] = None,
                   max_val: Optional[float] = None,
                   allow_zero: bool = True) -> None:
    """验证输入数值是否在有效范围内

    Args:
        value: 要验证的数值
        min_val: 最小值（包含），None表示不限制
        max_val: 最大值（包含），None表示不限制
        allow_zero: 是否允许为0

    Raises:
        ValidationError: 当数值不在有效范围内时抛出
        TypeError: 当输入不是数字类型时抛出
    """
    if not isinstance(value, (int, float)):
        raise TypeError(f"期望数字类型，得到 {type(value).__name__}")

    if not allow_zero and value == 0:
        raise ValidationError("数值不能为零")

    if min_val is not None and value < min_val:
        raise ValidationError(f"数值 {value} 小于最小值 {min_val}")

    if max_val is not None and value > max_val:
        raise ValidationError(f"数值 {value} 大于最大值 {max_val}")


def safe_divide(a: float, b: float, default: Optional[float] = None) -> Optional[float]:
    """安全的除法运算，除数为0时返回默认值

    Args:
        a: 被除数
        b: 除数
        default: 除数为0时返回的默认值

    Returns:
        除法结果，或默认值（当除数为0时）
    """
    try:
        return a / b
    except ZeroDivisionError:
        return default


def create_instance(class_name: str, *args, **kwargs) -> Optional[BaseClass]:
    """根据类名创建实例

    这是一个工厂函数，用于动态创建类实例。

    Args:
        class_name: 类的名称
        *args: 传递给构造函数的位置参数
        **kwargs: 传递给构造函数的关键字参数

    Returns:
        创建的实例，如果类不存在则返回None
    """
    from . import core
    cls = getattr(core, class_name, None)
    if cls and issubclass(cls, BaseClass):
        return cls(*args, **kwargs)
    return None


def batch_format(numbers: List[Union[int, float]], precision: int = DEFAULT_PRECISION) -> List[str]:
    """批量格式化数字列表

    Args:
        numbers: 数字列表
        precision: 小数精度

    Returns:
        格式化后的字符串列表
    """
    return [format_number(n, precision) for n in numbers]


async def async_calculate(a: float, b: float, op: str = "add") -> float:
    """异步计算函数示例

    Args:
        a: 第一个操作数
        b: 第二个操作数
        op: 操作类型，可选值: add, subtract, multiply, divide

    Returns:
        计算结果

    Raises:
        ValueError: 当操作类型不支持时抛出
    """
    if op == "add":
        return a + b
    elif op == "subtract":
        return a - b
    elif op == "multiply":
        return a * b
    elif op == "divide":
        if b == 0:
            raise ValueError("除数不能为零")
        return a / b
    else:
        raise ValueError(f"不支持的操作类型: {op}")

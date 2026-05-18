"""核心功能模块 - 包含基础类和计算器

这个模块提供了项目的核心功能，包括基类定义和计算器实现。
"""

from typing import List, Optional, Union, Dict, Any
from .exceptions import CalculationError


class BaseClass:
    """所有自定义类的基类

    提供了一些通用的方法和属性，所有业务类都应该继承自这个类。

    Attributes:
        name: 对象名称
        metadata: 存储任意元数据的字典
    """

    CLASS_TYPE: str = "base"
    """类类型标识常量"""

    DEFAULT_NAME: str = "Unnamed"
    """默认名称常量"""

    def __init__(self, name: Optional[str] = None, metadata: Optional[Dict[str, Any]] = None):
        """初始化基类实例

        Args:
            name: 对象名称，如果不提供则使用默认名称
            metadata: 元数据字典，用于存储额外信息
        """
        self.name = name or self.DEFAULT_NAME
        self.metadata = metadata or {}

    def get_info(self) -> str:
        """获取对象的描述信息

        Returns:
            包含对象名称和类类型的描述字符串
        """
        return f"{self.CLASS_TYPE}: {self.name}"

    def update_metadata(self, key: str, value: Any) -> None:
        """更新元数据

        Args:
            key: 元数据键名
            value: 元数据值
        """
        self.metadata[key] = value


class Calculator(BaseClass):
    """计算器类 - 提供基本的数学运算功能

    继承自BaseClass，实现了加减乘除等基本运算。

    Examples:
        >>> calc = Calculator("MyCalc")
        >>> calc.add(2, 3)
        5
        >>> calc.multiply(4, 5)
        20
    """

    CLASS_TYPE: str = "calculator"
    """计算器类类型标识"""

    PRECISION: int = 10
    """计算精度（小数位数）"""

    def __init__(self, name: str = "Calculator"):
        """初始化计算器

        Args:
            name: 计算器名称
        """
        super().__init__(name)
        self._history: List[float] = []

    def add(self, a: float, b: float) -> float:
        """两个数相加

        Args:
            a: 第一个加数
            b: 第二个加数

        Returns:
            两数之和

        Raises:
            TypeError: 如果输入不是数字类型
        """
        if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
            raise TypeError("参数必须是数字类型")
        result = a + b
        self._history.append(result)
        return result

    def subtract(self, a: float, b: float) -> float:
        """两个数相减

        Args:
            a: 被减数
            b: 减数

        Returns:
            两数之差
        """
        result = a - b
        self._history.append(result)
        return result

    def multiply(self, a: float, b: float) -> float:
        """两个数相乘

        Args:
            a: 第一个因数
            b: 第二个因数

        Returns:
            两数之积
        """
        result = a * b
        self._history.append(result)
        return result

    def divide(self, a: float, b: float) -> float:
        """两个数相除

        Args:
            a: 被除数
            b: 除数

        Returns:
            两数之商

        Raises:
            CalculationError: 当除数为0时抛出
        """
        if b == 0:
            raise CalculationError("除数不能为零")
        result = a / b
        self._history.append(result)
        return result

    def get_history(self) -> List[float]:
        """获取计算历史记录

        Returns:
            历史计算结果的列表
        """
        return self._history.copy()

    @property
    def last_result(self) -> Optional[float]:
        """获取最后一次计算结果

        Returns:
            最后一次计算结果，如果没有历史记录则返回None
        """
        if self._history:
            return self._history[-1]
        return None

    @classmethod
    def get_precision(cls) -> int:
        """获取计算精度

        Returns:
            当前设置的精度值
        """
        return cls.PRECISION

    @staticmethod
    def is_even(n: int) -> bool:
        """判断一个数是否为偶数

        Args:
            n: 要判断的整数

        Returns:
            如果是偶数返回True，否则返回False
        """
        return n % 2 == 0

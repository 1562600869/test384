"""异常定义模块 - 定义项目中使用的自定义异常

所有自定义异常都应该继承自ProjectBaseException。
"""


class ProjectBaseException(Exception):
    """项目异常基类

    所有自定义异常的基类，提供统一的错误处理接口。

    Attributes:
        message: 错误消息
        code: 错误代码
    """

    def __init__(self, message: str = "发生了一个错误", code: int = 500):
        """初始化异常

        Args:
            message: 错误描述信息
            code: 错误代码，默认为500
        """
        self.message = message
        self.code = code
        super().__init__(self.message)

    def __str__(self) -> str:
        """返回异常的字符串表示"""
        return f"[{self.code}] {self.message}"


class ValidationError(ProjectBaseException):
    """数据验证错误

    当输入数据不符合要求时抛出此异常。

    Examples:
        >>> raise ValidationError("数值必须大于0", code=400)
    """

    def __init__(self, message: str = "数据验证失败", code: int = 400):
        super().__init__(message, code)


class CalculationError(ProjectBaseException):
    """计算错误

    当计算过程中发生错误时抛出此异常，例如除以零、数值溢出等。
    """

    def __init__(self, message: str = "计算错误", code: int = 422):
        super().__init__(message, code)


class ConfigurationError(ProjectBaseException):
    """配置错误

    当配置项缺失或无效时抛出此异常。
    """

    def __init__(self, message: str = "配置错误", code: int = 500):
        super().__init__(message, code)


class NotFoundError(ProjectBaseException):
    """资源未找到错误

    当请求的资源不存在时抛出此异常。
    """

    def __init__(self, message: str = "资源未找到", code: int = 404):
        super().__init__(message, code)

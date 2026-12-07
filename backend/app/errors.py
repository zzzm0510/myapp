class ApiError(Exception):
    """业务异常，统一转换为 ApiResponse 结构。"""

    def __init__(self, status_code: int, code: int, message: str) -> None:
        self.status_code = status_code
        self.code = code
        self.message = message
        super().__init__(message)

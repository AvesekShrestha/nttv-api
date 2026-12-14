from authentication.domain.shared.domain_exception import DomainException


class InvalidRefreshToken(DomainException):
    def __init__(self, message: str = "Invalid refresh token", status: int = 401):
        super().__init__(message, status)


class RefreshTokenExpired(DomainException):
    def __init__(self, message: str = "Refresh token has expired", status: int = 401):
        super().__init__(message, status)


class RefreshTokenRevoked(DomainException):
    def __init__(self, message: str = "Refresh token has been revoked", status: int = 401):
        super().__init__(message, status)

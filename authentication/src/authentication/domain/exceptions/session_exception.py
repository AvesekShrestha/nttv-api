from authentication.domain.shared.domain_exception import DomainException


class InvalidSession(DomainException):
    def __init__(self, message: str = "Invalid session", status: int = 401):
        super().__init__(message, status)


class SessionExpired(DomainException):
    def __init__(self, message: str = "Session has expired", status: int = 401):
        super().__init__(message, status)


class SessionRevoked(DomainException):
    def __init__(self, message: str = "Session has been revoked", status: int = 401):
        super().__init__(message, status)

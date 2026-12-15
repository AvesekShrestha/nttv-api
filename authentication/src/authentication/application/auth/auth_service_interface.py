from abc import ABC, abstractmethod

from authentication.application.dto.forgot_password_dto import ForgotPasswordDTO, ResetPasswordDTO
from authentication.application.dto.otp_dto import (
    OTPResendDTO,
    OTPVerifyDTO,
)
from authentication.application.dto.token_dto import AccessTokenResponseDTO
from authentication.application.dto.user_response_dto import UserResponseDTO
from authentication.application.dto.login_response_dto import LoginResultDTO
from authentication.application.dto.login_dto import LoginDTO
from authentication.application.dto.register_dto import RegisterDTO


class IAuthService(ABC):

    @abstractmethod
    async def register(
        self,
        payload: RegisterDTO,
    ) -> UserResponseDTO:
        raise NotImplementedError

    @abstractmethod
    async def login(
        self,
        payload: LoginDTO,
    ) -> LoginResultDTO:
        raise NotImplementedError

    @abstractmethod
    async def logout(
        self,
        refresh_token: str,
    ) -> bool:
        raise NotImplementedError

    @abstractmethod
    async def refresh(
        self,
        refresh_token: str,
    ) -> AccessTokenResponseDTO:
        raise NotImplementedError

    @abstractmethod
    async def resend_otp(
        self,
        payload: OTPResendDTO,
    ) -> bool:
        raise NotImplementedError

    @abstractmethod
    async def verify_otp(
        self,
        payload: OTPVerifyDTO,
    ) -> bool:
        raise NotImplementedError

    @abstractmethod
    async def forgot_password(
        self,
        payload : ForgotPasswordDTO
    )-> None : 
        pass

    @abstractmethod
    async def reset_password(
            self,
            payload : ResetPasswordDTO
    ) -> bool : 
        pass

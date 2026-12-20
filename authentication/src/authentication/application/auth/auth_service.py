from datetime import timedelta
from io import RawIOBase

from authentication.application.dto.forgot_password_dto import ForgotPasswordDTO, ResetPasswordDTO
from authentication.config import settings

# Application interfaces
from authentication.application.auth.auth_service_interface import IAuthService
from authentication.application.interfaces.user_repository_interface import IUserRepository
from authentication.application.interfaces.token_repository_interface import ITokenRepository
from authentication.application.interfaces.session_repository_interface import ISessionRepository
from authentication.application.interfaces.otp_repository_interface import IOTPRepository
from authentication.application.interfaces.outbox_repository_interface import IOutboxRepository
from authentication.application.shared.hasher_interface import IHasher
from authentication.application.shared.id_generator_interface import IIdGenerator
from authentication.application.shared.jwt_generator_interface import IJWTGenerator
from authentication.application.shared.refresh_token_generator_interface import IRefreshTokenGenerator
from authentication.application.shared.datetime_provider_interface import IDateTimeProvider
from authentication.application.shared.otp_generator_interface import IOTPGenerator
from authentication.application.shared.unit_of_work_interface import IUnitOfWork
from authentication.application.shared.jwt_payload import JWTPayload

# Application DTOs
from authentication.application.dto.register_dto import RegisterDTO
from authentication.application.dto.login_dto import LoginDTO
from authentication.application.dto.login_response_dto import LoginResultDTO
from authentication.application.dto.user_response_dto import UserResponseDTO
from authentication.application.dto.token_dto import AccessTokenResponseDTO
from authentication.application.dto.otp_dto import OTPResendDTO, OTPVerifyDTO

# Application events
from authentication.application.events.user_created_event import UserCreatedEvent
from authentication.application.events.otp_event import OTPResendEvent

# Application mappers
from authentication.application.mappers.auth_mapper import AuthMapper
from authentication.application.mappers.user_mapper import UserMapper

# Application exceptions
from authentication.application.exceptions.user_exception import (
    UserAlreadyExists,
    UserNotFound,
)
from authentication.application.exceptions.password_exception import InvalidPassword
from authentication.application.exceptions.authentication_exception import AuthenticationRequired
from authentication.application.exceptions.otp_exceptions import OTPNotFound

# Domain aggregates
from authentication.domain.users.user_aggregrate import UserAggregrate
from authentication.domain.session.session_aggregate import SessionAggregate
from authentication.domain.token.token_aggregate import TokenAggregrate
from authentication.domain.otp.otp_aggregate import OTPAggregate
from authentication.domain.outbox.entity.outbox_event import OutboxEvent

# Domain exceptions
from authentication.domain.exceptions.session_exception import InvalidSession
from authentication.domain.exceptions.otp_exceptions import InvalidOTP, OTPExpired


class AuthService(IAuthService):

    def __init__(
        self,
        user_repository: IUserRepository,
        token_repository: ITokenRepository,
        session_repository: ISessionRepository,
        outbox_repository: IOutboxRepository,
        otp_repository: IOTPRepository,
        hasher: IHasher,
        id_generator: IIdGenerator,
        jwt_generator: IJWTGenerator,
        refresh_token_generator: IRefreshTokenGenerator,
        datetime_provider: IDateTimeProvider,
        otp_generator: IOTPGenerator,
        unit_of_work: IUnitOfWork,
    ):
        self._user_repository = user_repository
        self._token_repository = token_repository
        self._session_repository = session_repository
        self._outbox_repository = outbox_repository
        self._otp_repository = otp_repository
        self._hasher = hasher
        self._id_generator = id_generator
        self._jwt_generator = jwt_generator
        self._refresh_token_generator = refresh_token_generator
        self._datetime_provider = datetime_provider
        self._otp_generator = otp_generator
        self._unit_of_work = unit_of_work

    # --------------------------------------------------
    # REGISTER
    # --------------------------------------------------

    async def register(
        self,
        payload: RegisterDTO,
    ) -> UserResponseDTO:

        existing_user = await self._user_repository.get_by_email(
            payload.email
        )

        if existing_user is not None:
            raise UserAlreadyExists("Email is already registered")

        hashed_password = await self._hasher.hash(
            payload.password
        )

        user_id = self._id_generator.generate_user_id()

        user = UserAggregrate.create(
            id=user_id,
            username=payload.username,
            email=payload.email,
            password=hashed_password,
        )

        result = await self._user_repository.add(user)

        otp_id = self._id_generator.generate_random_id()
        raw_otp = self._otp_generator.generate()

        otp = OTPAggregate.create(
            id=otp_id,
            email=user.email,
            otp_hash=await self._hasher.hash(raw_otp),
        )

        await self._otp_repository.add(otp)

        event_data = UserCreatedEvent(
            user_id=user_id,
            email=user.email,
            otp=raw_otp,
        )

        event = OutboxEvent.create(
            key=user.id,
            event_id=self._id_generator.generate_event_id(),
            event_type="user.created",
            occurred_at=self._datetime_provider.now(),
            data=event_data.model_dump(mode="json"),
        )

        await self._outbox_repository.add(event)

        await self._unit_of_work.commit()

        return UserMapper.to_response(result)

    # --------------------------------------------------
    # LOGIN
    # --------------------------------------------------

    async def login(
        self,
        payload: LoginDTO,
    ) -> LoginResultDTO:

        user = await self._user_repository.get_by_email(
            payload.email
        )

        if user is None:
            raise UserNotFound("Invalid email or password")

        if not await self._hasher.verify(
            payload.password,
            user.password,
        ):
            raise InvalidPassword("Invalid email or password")

        now = self._datetime_provider.now()

        # Create a new session for every login
        session_id = self._id_generator.generate_random_id()

        session_expires_at = now + timedelta(
            days=settings.REFRESH_EXPIRE_DAYS
        )

        session = SessionAggregate.create(
            id=session_id,
            user_id=user.id,
            expires_at=session_expires_at,
        )

        # Generate refresh token
        refresh_token_id = self._id_generator.generate_refresh_token_id()

        refresh_token = self._refresh_token_generator.generate(
            refresh_token_id
        )

        refresh_token_hash = await self._hasher.hash(
            refresh_token
        )

        refresh_token_aggregate = TokenAggregrate.create(
            id=refresh_token_id,
            session_id=session.id,
            token_hash=refresh_token_hash,
            expires_at=session_expires_at,
        )

        # Generate access JWT with session ID
        jwt_payload = JWTPayload(
            sub=user.id,
            sid=session.id,
            role=user.role,
            iat=now,
            exp=now + timedelta(
                minutes=settings.JWT_ACCESS_EXPIRE_MINUTES
            ),
        )

        access_token = await self._jwt_generator.generate(
            jwt_payload
        )

        # Persist session and refresh token together
        await self._session_repository.add(session)
        await self._token_repository.add(refresh_token_aggregate)

        await self._unit_of_work.commit()

        return AuthMapper.login_response(
            user,
            access_token=access_token,
            refresh_token=refresh_token,
        )

    # --------------------------------------------------
    # LOGOUT
    # --------------------------------------------------

    async def logout(
        self,
        refresh_token: str,
    ) -> bool:

        try:
            token_id, _secret = refresh_token.split(".", 1)
        except ValueError:
            raise AuthenticationRequired("Invalid refresh token")

        token = await self._token_repository.get_by_id(
            token_id=token_id
        )

        if token is None:
            raise AuthenticationRequired("Invalid refresh token")

        valid_token = await self._hasher.verify(
            refresh_token,
            token.token_hash,
        )

        if not valid_token:
            raise AuthenticationRequired("Invalid refresh token")

        # Retrieve the session associated with this token
        session = await self._session_repository.get_by_id(
            session_id=token.session_id
        )

        if session is None:
            raise InvalidSession("Session does not exist")

        # Revoke all refresh tokens belonging to this session
        tokens = await self._token_repository.get_by_session_id(
            session_id=session.id
        )

        for refresh_token_aggregate in tokens:
            refresh_token_aggregate.revoke()

            await self._token_repository.update(
                refresh_token_aggregate
            )

        # Revoke the session
        session.revoke()

        await self._session_repository.update(session)

        await self._unit_of_work.commit()

        return True

    # --------------------------------------------------
    # REFRESH
    # --------------------------------------------------

    async def refresh(
        self,
        refresh_token: str,
    ) -> AccessTokenResponseDTO:

        try:
            token_id, _secret = refresh_token.split(".", 1)
        except ValueError:
            raise AuthenticationRequired("Invalid refresh token")

        token = await self._token_repository.get_by_id(
            token_id=token_id
        )

        if token is None:
            raise AuthenticationRequired("Invalid refresh token")

        # Verify raw refresh token against stored hash
        valid_token = await self._hasher.verify(
            refresh_token,
            token.token_hash,
        )

        if not valid_token:
            raise AuthenticationRequired("Invalid refresh token")

        # Validate refresh token state
        token.validate()

        # Retrieve associated session
        session = await self._session_repository.get_by_id(
            session_id=token.session_id
        )

        if session is None:
            raise InvalidSession("Session does not exist")

        # Validate session state
        session.validate()

        # Retrieve user through the session
        user = await self._user_repository.get_by_id(
            user_id=session.user_id
        )

        if user is None:
            raise AuthenticationRequired("User does not exist")

        if user.id != session.user_id:
            raise InvalidSession("Session does not belong to this user")

        now = self._datetime_provider.now()

        # Update session activity
        session.update_last_active()

        await self._session_repository.update(session)

        # Generate a new access token using the same session
        jwt_payload = JWTPayload(
            sub=user.id,
            sid=session.id,
            role=user.role,
            iat=now,
            exp=now + timedelta(
                minutes=settings.JWT_ACCESS_EXPIRE_MINUTES
            ),
        )

        access_token = await self._jwt_generator.generate(
            jwt_payload
        )

        await self._unit_of_work.commit()

        return AccessTokenResponseDTO(
            access_token=access_token
        )

    # --------------------------------------------------
    # RESEND OTP
    # --------------------------------------------------

    async def resend_otp(
        self,
        payload: OTPResendDTO,
    ) -> bool:

        existing_otp = await self._otp_repository.get_by_email(
            payload.email
        )

        if existing_otp is not None and existing_otp.is_usable(
            self._datetime_provider.now()
        ):
            existing_otp.mark_consumed()

            await self._otp_repository.update(existing_otp)

        user = await self._user_repository.get_by_email(
            payload.email
        )

        if user is None:
            raise UserNotFound("User doesn't exist")

        raw_otp = self._otp_generator.generate()
        otp_id = self._id_generator.generate_random_id()

        new_otp = OTPAggregate.create(
            id=otp_id,
            email=payload.email,
            otp_hash=await self._hasher.hash(raw_otp),
        )

        event_data = OTPResendEvent(
            user_id=user.id,
            email=payload.email,
            otp=raw_otp,
        )

        event = OutboxEvent.create(
            key=otp_id,
            event_id=self._id_generator.generate_event_id(),
            event_type="otp.resend",
            occurred_at=self._datetime_provider.now(),
            data=event_data.model_dump(mode="json"),
        )

        await self._otp_repository.add(new_otp)
        await self._outbox_repository.add(event)

        await self._unit_of_work.commit()

        return True

    # --------------------------------------------------
    # VERIFY OTP
    # --------------------------------------------------

    async def verify_otp(
        self,
        payload: OTPVerifyDTO,
    ) -> bool:

        otp = await self._otp_repository.get_by_email(
            payload.email
        )

        if otp is None:
            raise OTPNotFound("OTP not found")

        now = self._datetime_provider.now()

        if not otp.is_usable(now):
            raise OTPExpired("OTP is expired or no longer usable")

        verified = await self._hasher.verify(
            payload.otp,
            otp.otp_hash,
        )

        if not verified:
            otp.record_failed_attempt()

            await self._otp_repository.update(otp)
            await self._unit_of_work.commit()

            raise InvalidOTP("Invalid OTP")

        otp.mark_consumed()

        user = await self._user_repository.get_by_email(
            payload.email
        )

        if user is None:
            raise UserNotFound(
                f"User with email: {payload.email} not found"
            )

        user.change_activation(activation=True)

        await self._user_repository.update(user)
        await self._otp_repository.update(otp)

        await self._unit_of_work.commit()

        return True

    async def forgot_password(self, payload: ForgotPasswordDTO) -> None:

        user = await self._user_repository.get_by_email(email=payload.email)
        if user is None : 
            raise UserNotFound("User not found")

        otp = self._otp_generator.generate()
        hashed_otp = await self._hasher.hash(password=otp)

        otp_id = self._id_generator.generate_random_id()
        otp_aggregate = OTPAggregate.create(
            id=otp_id,
            email=payload.email,
            otp_hash=hashed_otp
        )
        await self._otp_repository.add(aggregate=otp_aggregate)

        otp_event_payload = OTPResendEvent(
            user_id=user.id,
            email=payload.email,
            otp=otp
        )

        otp_event = OutboxEvent.create(
            key=otp_id,
            event_id=self._id_generator.generate_event_id(),
            event_type="otp.resend",
            occurred_at=self._datetime_provider.now(),
            data=otp_event_payload.model_dump(mode="json")
        )

        await self._outbox_repository.add(event=otp_event)
        await self._unit_of_work.commit()

        return None

    async def reset_password(self, payload: ResetPasswordDTO) -> bool:

        otp : OTPAggregate | None = await self._otp_repository.get_by_email(payload.email)

        if otp is None : raise OTPNotFound("No valid otp present for this user")

        if not otp.is_usable(self._datetime_provider.now()):
            raise OTPExpired("OTP is expired")

        valid_otp = await self._hasher.verify(password=payload.otp, hashed_password=otp.otp_hash)

        if not valid_otp : 
            otp.record_failed_attempt()

            await self._otp_repository.update(otp)
            await self._unit_of_work.commit()

            raise InvalidOTP("Invalid otp")

        otp.mark_consumed()

        if payload.new_password != payload.confirm_password : 
            raise InvalidPassword("Confirm and new password shouold match")

        user = await self._user_repository.get_by_email(email=payload.email)

        if user is None : 
            raise UserNotFound("User with email doesnot exist")

        hashed_password = await self._hasher.hash(password=payload.new_password)
        user.change_password(password=hashed_password)

        otp.mark_consumed()
        await self._otp_repository.update(aggregate=otp)
        await self._user_repository.update(aggregate=user)
        await self._unit_of_work.commit()

        return True


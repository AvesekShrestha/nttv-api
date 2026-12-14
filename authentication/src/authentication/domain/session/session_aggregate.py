from dataclasses import dataclass
from datetime import datetime, timezone

from authentication.domain.shared.aggregrate import AggregrateRoot
from authentication.domain.exceptions.session_exception import (
    InvalidSession,
    SessionExpired,
    SessionRevoked,
)


@dataclass
class SessionAggregate(AggregrateRoot[str]):

    _user_id: str
    _device_name: str | None
    _user_agent: str | None
    _ip_address: str | None
    _created_at: datetime
    _expires_at: datetime
    _last_active_at: datetime | None = None
    _revoked_at: datetime | None = None

    @property
    def user_id(self) -> str:
        return self._user_id

    @property
    def device_name(self) -> str | None:
        return self._device_name

    @property
    def user_agent(self) -> str | None:
        return self._user_agent

    @property
    def ip_address(self) -> str | None:
        return self._ip_address

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @property
    def expires_at(self) -> datetime:
        return self._expires_at

    @property
    def last_active_at(self) -> datetime | None:
        return self._last_active_at

    @property
    def revoked_at(self) -> datetime | None:
        return self._revoked_at

    @property
    def is_revoked(self) -> bool:
        return self._revoked_at is not None

    @property
    def is_expired(self) -> bool:
        return datetime.now(timezone.utc) >= self._expires_at

    @property
    def is_active(self) -> bool:
        return not self.is_revoked and not self.is_expired

    @property
    def is_activated(self) -> bool:
        return self._last_active_at is not None

    @staticmethod
    def create(
        id: str,
        user_id: str,
        expires_at: datetime,
        device_name: str | None = None,
        user_agent: str | None = None,
        ip_address: str | None = None,
    ) -> "SessionAggregate":

        return SessionAggregate(
            _id=id,
            _user_id=user_id,
            _device_name=device_name,
            _user_agent=user_agent,
            _ip_address=ip_address,
            _created_at=datetime.now(timezone.utc),
            _expires_at=expires_at,
            _last_active_at=None,
        )

    def validate(self) -> None:
        if self.is_revoked:
            raise SessionRevoked()

        if self.is_expired:
            raise SessionExpired()

    def update_last_active(self) -> None:
        self.validate()
        self._last_active_at = datetime.now(timezone.utc)

    def revoke(self) -> None:
        # Revocation is idempotent.
        if self.is_revoked:
            return

        # Allow revoking even expired sessions for cleanup/audit purposes.
        self._revoked_at = datetime.now(timezone.utc)

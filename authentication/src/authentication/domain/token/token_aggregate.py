from dataclasses import dataclass
from datetime import datetime, timezone

from authentication.domain.shared.aggregrate import AggregrateRoot
from authentication.domain.exceptions.refresh_token_exception import (
    InvalidRefreshToken,
    RefreshTokenExpired,
    RefreshTokenRevoked,
)


@dataclass
class TokenAggregrate(AggregrateRoot[str]):

    _session_id: str
    _token_hash: str
    _expires_at: datetime
    _created_at: datetime
    _revoked_at: datetime | None = None

    @property
    def session_id(self) -> str:
        return self._session_id

    @property
    def token_hash(self) -> str:
        return self._token_hash

    @property
    def expires_at(self) -> datetime:
        return self._expires_at

    @property
    def created_at(self) -> datetime:
        return self._created_at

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
    def is_valid(self) -> bool:
        return not self.is_revoked and not self.is_expired

    @staticmethod
    def create(
        id: str,
        session_id: str,
        token_hash: str,
        expires_at: datetime,
    ) -> "TokenAggregrate":

        return TokenAggregrate(
            _id=id,
            _session_id=session_id,
            _token_hash=token_hash,
            _expires_at=expires_at,
            _created_at=datetime.now(timezone.utc),
        )

    def validate(self) -> None:
        if self.is_revoked:
            raise RefreshTokenRevoked()

        if self.is_expired:
            raise RefreshTokenExpired()

    def revoke(self) -> None:
        # Revocation is idempotent.
        if self.is_revoked:
            return

        # Allow revocation even after expiration for cleanup/audit purposes.
        self._revoked_at = datetime.now(timezone.utc)

from authentication.domain.token.token_aggregate import TokenAggregrate
from authentication.infrastructure.persistence.sqlalchemy.models.token_model import RefreshToken


class TokenMapper:

    @staticmethod
    def to_domain(model: RefreshToken) -> TokenAggregrate:
        return TokenAggregrate(
            _id=model.id,
            _session_id=model.session_id,
            _token_hash=model.token_hash,
            _expires_at=model.expires_at,
            _created_at=model.created_at,
            _revoked_at=model.revoked_at,
        )

    @staticmethod
    def to_model(aggregate: TokenAggregrate) -> RefreshToken:
        return RefreshToken(
            id=aggregate.id,
            session_id=aggregate.session_id,
            token_hash=aggregate.token_hash,
            expires_at=aggregate.expires_at,
            created_at=aggregate.created_at,
            revoked_at=aggregate.revoked_at,
        )

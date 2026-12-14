from authentication.domain.session.session_aggregate import SessionAggregate
from authentication.infrastructure.persistence.sqlalchemy.models.session_model import (
    UserSession,
)

class SessionMapper:

    @staticmethod
    def to_domain(
        model: UserSession,
    ) -> SessionAggregate:

        return SessionAggregate(
            _id=model.id,
            _user_id=model.user_id,
            _device_name=model.device_name,
            _user_agent=model.user_agent,
            _ip_address=model.ip_address,
            _created_at=model.created_at,
            _last_active_at=model.last_active_at,
            _expires_at=model.expires_at,
            _revoked_at=model.revoked_at,
        )

    @staticmethod
    def to_model(
        session: SessionAggregate,
    ) -> UserSession:

        return UserSession(
            id=session.id,
            user_id=session.user_id,
            device_name=session.device_name,
            user_agent=session.user_agent,
            ip_address=session.ip_address,
            created_at=session.created_at,
            last_active_at=session.last_active_at,
            expires_at=session.expires_at,
            revoked_at=session.revoked_at,
        )

    @staticmethod
    def update_model(
        model: UserSession,
        session: SessionAggregate,
    ) -> UserSession:

        model.user_id = session.user_id
        model.device_name = session.device_name
        model.user_agent = session.user_agent
        model.ip_address = session.ip_address
        model.last_active_at = session.last_active_at
        model.expires_at = session.expires_at
        model.revoked_at = session.revoked_at

        return model

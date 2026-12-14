from datetime import datetime, timezone

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from authentication.application.interfaces.session_repository_interface import ISessionRepository
from authentication.domain.session.session_aggregate import SessionAggregate
from authentication.infrastructure.persistence.sqlalchemy.mappers.session_mapper import (
    SessionMapper,
)
from authentication.infrastructure.persistence.sqlalchemy.models.session_model import (
    UserSession,
)


class SessionRepository(ISessionRepository):

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(
        self,
        session_id: str,
    ) -> SessionAggregate | None:

        result = await self.session.execute(
            select(UserSession).where(
                UserSession.id == session_id
            )
        )

        model = result.scalar_one_or_none()

        if model is None:
            return None

        return SessionMapper.to_domain(model)

    async def get_by_user_id(
        self,
        user_id: str,
    ) -> list[SessionAggregate]:

        result = await self.session.execute(
            select(UserSession).where(
                UserSession.user_id == user_id
            )
        )

        models = result.scalars().all()

        return [
            SessionMapper.to_domain(model)
            for model in models
        ]

    async def get_active_by_user_id(
        self,
        user_id: str,
    ) -> list[SessionAggregate]:

        result = await self.session.execute(
            select(UserSession).where(
                UserSession.user_id == user_id,
                UserSession.revoked_at.is_(None),
                UserSession.expires_at > func.now(),
            )
        )

        models = result.scalars().all()

        return [
            SessionMapper.to_domain(model)
            for model in models
        ]

    async def get_unactivated_sessions(
        self,
        user_id: str,
        before: datetime,
    ) -> list[SessionAggregate]:

        result = await self.session.execute(
            select(UserSession).where(
                UserSession.user_id == user_id,
                UserSession.last_active_at.is_(None),
                UserSession.created_at < before,
                UserSession.revoked_at.is_(None),
            )
        )

        models = result.scalars().all()

        return [
            SessionMapper.to_domain(model)
            for model in models
        ]

    async def add(
        self,
        session: SessionAggregate,
    ) -> None:

        model = SessionMapper.to_model(session)

        self.session.add(model)

    async def update(
        self,
        session: SessionAggregate,
    ) -> None:

        result = await self.session.execute(
            select(UserSession).where(
                UserSession.id == session.id
            )
        )

        model = result.scalar_one_or_none()

        if model is None:
            raise ValueError(
                f"Session with ID {session.id} not found"
            )

        SessionMapper.update_model(
            model=model,
            session=session,
        )

    async def delete(
        self,
        session_id: str,
    ) -> None:

        await self.session.execute(
            delete(UserSession).where(
                UserSession.id == session_id
            )
        )

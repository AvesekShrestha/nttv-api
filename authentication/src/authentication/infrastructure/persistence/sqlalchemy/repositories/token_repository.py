from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from authentication.application.interfaces.token_repository_interface import (
    ITokenRepository,
)
from authentication.domain.token.token_aggregate import TokenAggregrate
from authentication.infrastructure.persistence.sqlalchemy.mappers.token_infrastructure_mapper import (
    TokenMapper,
)
from authentication.infrastructure.persistence.sqlalchemy.models.token_model import (
    RefreshToken,
)


class TokenRepository(ITokenRepository):

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(
        self,
        token_id: str,
    ) -> TokenAggregrate | None:

        statement = select(RefreshToken).where(
            RefreshToken.id == token_id
        )

        result = await self.session.execute(statement)
        token = result.scalar_one_or_none()

        if token is None:
            return None

        return TokenMapper.to_domain(token)

    async def get_by_session_id(
        self,
        session_id: str,
    ) -> list[TokenAggregrate]:

        statement = select(RefreshToken).where(
            RefreshToken.session_id == session_id
        )

        result = await self.session.execute(statement)
        tokens = result.scalars().all()

        return [
            TokenMapper.to_domain(token)
            for token in tokens
        ]

    async def get_active_by_session_id(
        self,
        session_id: str,
    ) -> list[TokenAggregrate]:

        statement = select(RefreshToken).where(
            RefreshToken.session_id == session_id,
            RefreshToken.revoked_at.is_(None),
            RefreshToken.expires_at > func.now(),
        )

        result = await self.session.execute(statement)
        tokens = result.scalars().all()

        return [
            TokenMapper.to_domain(token)
            for token in tokens
        ]

    async def add(
        self,
        aggregate: TokenAggregrate,
    ) -> TokenAggregrate:

        refresh_token = TokenMapper.to_model(aggregate)

        self.session.add(refresh_token)
        await self.session.flush()

        return TokenMapper.to_domain(refresh_token)

    async def update(
        self,
        aggregate: TokenAggregrate,
    ) -> None:

        token = TokenMapper.to_model(aggregate)

        await self.session.merge(token)
        await self.session.flush()

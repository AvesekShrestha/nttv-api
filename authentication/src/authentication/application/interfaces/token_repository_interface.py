from abc import ABC, abstractmethod

from authentication.domain.token.token_aggregate import TokenAggregrate


class ITokenRepository(ABC):

    @abstractmethod
    async def get_by_id(
        self,
        token_id: str,
    ) -> TokenAggregrate | None:
        raise NotImplementedError

    @abstractmethod
    async def get_by_session_id(
        self,
        session_id: str,
    ) -> list[TokenAggregrate]:
        raise NotImplementedError

    @abstractmethod
    async def get_active_by_session_id(
        self,
        session_id: str,
    ) -> list[TokenAggregrate]:
        raise NotImplementedError

    @abstractmethod
    async def add(
        self,
        aggregate: TokenAggregrate,
    ) -> TokenAggregrate:
        raise NotImplementedError

    @abstractmethod
    async def update(
        self,
        aggregate: TokenAggregrate,
    ) -> None:
        raise NotImplementedError

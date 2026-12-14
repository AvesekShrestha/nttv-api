from abc import ABC, abstractmethod
from datetime import datetime

from authentication.domain.session.session_aggregate import (
    SessionAggregate,
)

class ISessionRepository(ABC):

    @abstractmethod
    async def get_by_id(
        self,
        session_id: str,
    ) -> SessionAggregate | None:
        raise NotImplementedError

    @abstractmethod
    async def get_by_user_id(
        self,
        user_id: str,
    ) -> list[SessionAggregate]:
        raise NotImplementedError

    @abstractmethod
    async def get_active_by_user_id(
        self,
        user_id: str,
    ) -> list[SessionAggregate]:
        raise NotImplementedError

    @abstractmethod
    async def get_unactivated_sessions(
        self,
        user_id: str,
        before: datetime,
    ) -> list[SessionAggregate]:
        raise NotImplementedError

    @abstractmethod
    async def add(
        self,
        session: SessionAggregate,
    ) -> None:
        raise NotImplementedError

    @abstractmethod
    async def update(
        self,
        session: SessionAggregate,
    ) -> None:
        raise NotImplementedError

    @abstractmethod
    async def delete(
        self,
        session_id: str,
    ) -> None:
        raise NotImplementedError

from abc import ABC, abstractmethod

from ticket.domain.comment.comment_aggregate import (
    TicketCommentAggregate,
)


class ITicketCommentRepository(ABC):

    @abstractmethod
    async def add(
        self,
        comment: TicketCommentAggregate,
    ) -> None:
        pass

    @abstractmethod
    async def get_by_id(
        self,
        comment_id: str,
    ) -> TicketCommentAggregate | None:
        pass

    @abstractmethod
    async def get_by_ticket_id(
        self,
        ticket_id: str,
    ) -> list[TicketCommentAggregate]:
        pass

    @abstractmethod
    async def get_by_assignment_id(
        self,
        assignment_id: str,
    ) -> list[TicketCommentAggregate]:
        pass

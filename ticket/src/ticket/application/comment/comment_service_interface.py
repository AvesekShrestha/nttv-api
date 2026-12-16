from abc import ABC, abstractmethod

from ticket.application.comment.dto.comment_create_dto import (
    TicketCommentCreateDTO,
)
from ticket.application.comment.dto.comment_response_dto import (
    TicketCommentResponseDTO,
)


class ITicketCommentService(ABC):

    @abstractmethod
    async def create(
        self,
        ticket_id: str,
        assignment_id: str,
        created_by: str,
        payload: TicketCommentCreateDTO,
    ) -> TicketCommentResponseDTO:
        pass

    @abstractmethod
    async def get_by_id(
        self,
        comment_id: str,
    ) -> TicketCommentResponseDTO: 
        pass

    @abstractmethod
    async def get_by_ticket_id(
        self,
        ticket_id: str,
    ) -> list[TicketCommentResponseDTO]:
        pass

    @abstractmethod
    async def get_by_assignment_id(
        self,
        assignment_id: str,
    ) -> list[TicketCommentResponseDTO]:
        pass

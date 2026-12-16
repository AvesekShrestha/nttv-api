from datetime import datetime, timezone
from uuid import uuid4

from ticket.application.comment.dto.comment_create_dto import (
    TicketCommentCreateDTO,
)
from ticket.application.comment.dto.comment_response_dto import (
    TicketCommentResponseDTO,
)
from ticket.application.exceptions.comment_exception import TicketCommentNotFound
from ticket.application.interfaces.ticket_comment_repository_interface import (
    ITicketCommentRepository,
)
from ticket.application.comment.comment_service_interface import (
    ITicketCommentService,
)
from ticket.domain.comment.comment_aggregate import (
    TicketCommentAggregate,
)


class TicketCommentService(ITicketCommentService):

    def __init__(
        self,
        ticket_comment_repository: ITicketCommentRepository,
    ):
        self._ticket_comment_repository = ticket_comment_repository

    async def create(
        self,
        ticket_id: str,
        assignment_id: str,
        created_by: str,
        payload: TicketCommentCreateDTO,
    ) -> TicketCommentResponseDTO:

        comment = TicketCommentAggregate.create(
            id=uuid4().hex[:30],
            ticket_id=ticket_id,
            assignment_id=assignment_id,
            created_by=created_by,
            content=payload.content,
            created_at=datetime.now(timezone.utc),
        )

        await self._ticket_comment_repository.add(comment)

        return self._to_response(comment)

    async def get_by_id(
        self,
        comment_id: str,
    ) -> TicketCommentResponseDTO:

        comment = await self._ticket_comment_repository.get_by_id(
            comment_id
        )

        if comment is None:
            raise TicketCommentNotFound("Ticket Comment Not found")

        return self._to_response(comment)

    async def get_by_ticket_id(
        self,
        ticket_id: str,
    ) -> list[TicketCommentResponseDTO]:

        comments = await self._ticket_comment_repository.get_by_ticket_id(
            ticket_id
        )

        return [
            self._to_response(comment)
            for comment in comments
        ]

    async def get_by_assignment_id(
        self,
        assignment_id: str,
    ) -> list[TicketCommentResponseDTO]:

        comments = await self._ticket_comment_repository.get_by_assignment_id(
            assignment_id
        )

        return [
            self._to_response(comment)
            for comment in comments
        ]

    @staticmethod
    def _to_response(
        comment: TicketCommentAggregate,
    ) -> TicketCommentResponseDTO:

        return TicketCommentResponseDTO(
            id=comment.id,
            ticket_id=comment.ticket_id,
            assignment_id=comment.assignment_id,
            created_by=comment.created_by,
            content=comment.content,
            created_at=comment.created_at,
        )

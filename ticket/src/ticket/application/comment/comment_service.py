from datetime import datetime, timezone
from uuid import uuid4

from fastapi import status
from pydantic.warnings import ArbitraryTypeWarning

from ticket.application.comment.dto.comment_create_dto import (
    TicketCommentCreateDTO,
)
from ticket.application.comment.dto.comment_response_dto import (
    TicketCommentResponseDTO,
)
from ticket.application.comment.exceptions.agent_not_responsible_exception import AgentNotResponsible
from ticket.application.exceptions.comment_exception import TicketCommentNotFound 
from ticket.application.exceptions.ticket_exception import TicketNotFound, TicketAlreadyResolved
from ticket.application.interfaces.assignment_repository_interface import IAssignmentRepository
from ticket.application.interfaces.ticket_comment_repository_interface import (
    ITicketCommentRepository,
)
from ticket.application.comment.comment_service_interface import (
    ITicketCommentService,
)
from ticket.application.interfaces.ticket_repository_interface import ITicketRepository
from ticket.application.shared.id_generator_interface import IIdGenerator
from ticket.application.shared.unit_of_work_interface import IUnitOfWork
from ticket.domain.assignment.assignment_aggregate import AssignmentAggregate
from ticket.domain.assignment.exceptions.assignment_exception import AssignmentNotFound
from ticket.domain.comment.comment_aggregate import (
    TicketCommentAggregate,
)
from ticket.domain.ticket.ticket_status import TicketStatus


class TicketCommentService(ITicketCommentService):

    def __init__(
        self,
        ticket_comment_repository: ITicketCommentRepository,
        ticket_repository : ITicketRepository,
        assignment_repository : IAssignmentRepository,
        id_generator : IIdGenerator,
        unit_of_work : IUnitOfWork
    ):
        self._ticket_comment_repository = ticket_comment_repository
        self._ticket_repository = ticket_repository
        self._assignment_repository = assignment_repository
        self._id_generator= id_generator
        self._unit_of_work= unit_of_work

    async def create(
        self,
        ticket_id: str,
        created_by: str,
        payload: TicketCommentCreateDTO,
    ) -> TicketCommentResponseDTO:

        ticket = await self._ticket_repository.get_by_id(ticket_id=ticket_id)

        if ticket is None : 
            raise TicketNotFound(f"Ticket not found with id {ticket_id}")

        if ticket.status == TicketStatus.COMPLETED or ticket.status == TicketStatus.RESOLVED or ticket.status == TicketStatus.CLOSED :
            raise TicketAlreadyResolved("Ticket Already resolved")

        if ticket.current_assignment_id is None:
            raise AssignmentNotFound("Assignment hasn't been made")

        assignment : AssignmentAggregate | None = await self._assignment_repository.get_by_id(assignment_id=ticket.current_assignment_id)

        if assignment is None :
            raise AssignmentNotFound(f"Assignment not found")

        if assignment.responsible_agent_id != created_by : 
            raise AgentNotResponsible("Agnet is not responsible agent for this ticket")

        comment = TicketCommentAggregate.create( 
            id=self._id_generator.generate_random_id(),
            ticket_id=ticket_id,
            created_by=created_by,
            content=payload.content,
            created_at=datetime.now(timezone.utc),
        )

        await self._ticket_comment_repository.add(comment)
        await self._unit_of_work.commit()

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

    @staticmethod
    def _to_response(
        comment: TicketCommentAggregate,
    ) -> TicketCommentResponseDTO:

        return TicketCommentResponseDTO(
            id=comment.id,
            ticket_id=comment.ticket_id,
            created_by=comment.created_by,
            content=comment.content,
            created_at=comment.created_at,
        )

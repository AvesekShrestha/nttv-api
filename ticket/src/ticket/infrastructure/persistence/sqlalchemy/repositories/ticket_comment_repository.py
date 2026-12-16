from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ticket.application.interfaces.ticket_comment_repository_interface import (
    ITicketCommentRepository,
)

from ticket.domain.comment.comment_aggregate import (
    TicketCommentAggregate,
)

from ticket.infrastructure.persistence.sqlalchemy.models.ticket_comment_model import (
    TicketComment,
)

from ticket.infrastructure.persistence.sqlalchemy.mappers.ticket_comment_mapper import (
    TicketCommentMapper,
)


class TicketCommentRepository(ITicketCommentRepository):

    def __init__(
        self,
        session: AsyncSession,
    ):
        self.session = session

    async def add(
        self,
        comment: TicketCommentAggregate,
    ) -> None:

        model = TicketCommentMapper.to_model(comment)

        self.session.add(model)

        await self.session.flush()

    async def get_by_id(
        self,
        comment_id: str,
    ) -> TicketCommentAggregate | None:

        statement = select(TicketComment).where(
            TicketComment.id == comment_id
        )

        result = await self.session.execute(statement)

        model = result.scalar_one_or_none()

        if model is None:
            return None

        return TicketCommentMapper.to_domain(model)

    async def get_by_ticket_id(
        self,
        ticket_id: str,
    ) -> list[TicketCommentAggregate]:

        statement = (
            select(TicketComment)
            .where(TicketComment.ticket_id == ticket_id)
            .order_by(TicketComment.created_at.asc())
        )

        result = await self.session.execute(statement)

        models = result.scalars().all()

        return [
            TicketCommentMapper.to_domain(model)
            for model in models
        ]

    async def get_by_assignment_id(
        self,
        assignment_id: str,
    ) -> list[TicketCommentAggregate]:

        statement = (
            select(TicketComment)
            .where(TicketComment.assignment_id == assignment_id)
            .order_by(TicketComment.created_at.asc())
        )

        result = await self.session.execute(statement)

        models = result.scalars().all()

        return [
            TicketCommentMapper.to_domain(model)
            for model in models
        ]

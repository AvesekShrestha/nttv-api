from ticket.domain.comment.comment_aggregate import (
    TicketCommentAggregate,
)

from ticket.infrastructure.persistence.sqlalchemy.models.ticket_comment_model import (
    TicketComment,
)

class TicketCommentMapper:

    @staticmethod
    def to_domain(
        model: TicketComment,
    ) -> TicketCommentAggregate:

        return TicketCommentAggregate.create(
            id=model.id,
            ticket_id=model.ticket_id,
            assignment_id=model.assignment_id,
            created_by=model.created_by,
            content=model.content,
            created_at=model.created_at,
        )

    @staticmethod
    def to_model(
        aggregate: TicketCommentAggregate,
    ) -> TicketComment:

        return TicketComment(
            id=aggregate.id,
            ticket_id=aggregate.ticket_id,
            assignment_id=aggregate.assignment_id,
            created_by=aggregate.created_by,
            content=aggregate.content,
            created_at=aggregate.created_at,
        )

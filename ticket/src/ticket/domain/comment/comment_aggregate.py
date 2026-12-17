from dataclasses import dataclass
from datetime import datetime

from ticket.application.exceptions.comment_exception import InvalidComment
from ticket.domain.shared.aggregate import AggregrateRoot


@dataclass
class TicketCommentAggregate(AggregrateRoot[str]):
    _ticket_id: str
    _created_by: str
    _content: str
    _created_at: datetime | None = None

    @property
    def ticket_id(self) -> str:
        return self._ticket_id

    @property
    def created_by(self) -> str:
        return self._created_by

    @property
    def content(self) -> str:
        return self._content

    @property
    def created_at(self) -> datetime | None:
        return self._created_at

    @staticmethod
    def create(
        id: str,
        ticket_id: str,
        created_by: str,
        content: str,
        created_at: datetime,
    ) -> "TicketCommentAggregate":

        if not content or not content.strip():
            raise InvalidComment("Comment content cannot be empty")

        return TicketCommentAggregate(
            _id=id,
            _ticket_id=ticket_id,
            _created_by=created_by,
            _content=content,
            _created_at=created_at,
        )

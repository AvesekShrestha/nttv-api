from dataclasses import dataclass
from datetime import datetime

from ticket.domain.shared.aggregate import AggregrateRoot


@dataclass
class TicketCommentAggregate(AggregrateRoot[str]):
    _ticket_id: str
    _assignment_id: str
    _created_by: str
    _content: str

    _created_at: datetime | None = None

    @property
    def ticket_id(self) -> str:
        return self._ticket_id

    @property
    def assignment_id(self) -> str:
        return self._assignment_id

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
        assignment_id: str,
        created_by: str,
        content: str,
        created_at: datetime,
    ) -> "TicketCommentAggregate":

        if not content or not content.strip():
            raise ValueError("Comment content cannot be empty")

        return TicketCommentAggregate(
            _id=id,
            _ticket_id=ticket_id,
            _assignment_id=assignment_id,
            _created_by=created_by,
            _content=content,
            _created_at=created_at,
        )

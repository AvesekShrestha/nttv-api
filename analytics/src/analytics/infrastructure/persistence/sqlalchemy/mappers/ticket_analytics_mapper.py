from analytics.infrastructure.persistence.sqlalchemy.models.ticket_analytics_model import (
    TicketAnalyticsModel,
)
from analytics.domain.ticket_analytics.entity.ticket_analytics_entity import (
    TicketAnalyticsEntity,
)
from analytics.domain.events.ticket_created_event import (
    TicketLocationDTO,
)


class TicketAnalyticsMapper:

    @staticmethod
    def to_model(entity: TicketAnalyticsEntity) -> TicketAnalyticsModel:
        return TicketAnalyticsModel(
            ticket_id=entity.id,
            category_id=entity.category_id,
            created_by=entity.created_by,
            priority=entity.priority,
            current_status=entity.current_status,
            created_at=entity.created_at,
            location=(
                {
                    "latitude": entity.location.latitude,
                    "longitude": entity.location.longitude,
                }
                if entity.location
                else None
            ),
            resolved_at=entity.resolved_at,
            resolved_by=entity.resolved_by,
        )

    @staticmethod
    def to_domain(model: TicketAnalyticsModel) -> TicketAnalyticsEntity:
        return TicketAnalyticsEntity(
            ticket_id=model.ticket_id,
            category_id=model.category_id,
            created_by=model.created_by,
            priority=model.priority,
            current_status=model.current_status,
            created_at=model.created_at,
            location=(
                TicketLocationDTO(
                    latitude=model.location["latitude"],
                    longitude=model.location["longitude"],
                )
                if model.location
                else None
            ),
            resolved_at=model.resolved_at,
            resolved_by=model.resolved_by,
        )

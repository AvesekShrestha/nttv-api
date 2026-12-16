from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ticket.application.comment.comment_service_interface import (
    ITicketCommentService,
)
from ticket.application.comment.dto.comment_create_dto import (
    TicketCommentCreateDTO,
)
from ticket.application.comment.dto.comment_response_dto import (
    TicketCommentResponseDTO,
)
from ticket.application.shared.jwt_payload import JWTPayload

from ticket.api.rest_api.v1.dependencies.authentication import (
    get_current_user,
)

from ticket.config.container import container
from ticket.infrastructure.persistence.sqlalchemy.database import get_session


router = APIRouter()


@router.post(
    "/",
    response_model=TicketCommentResponseDTO,
)
async def create(
    ticket_id: str,
    assignment_id: str,
    payload: TicketCommentCreateDTO,
    session: AsyncSession = Depends(get_session),
    user: JWTPayload = Depends(get_current_user),
) -> TicketCommentResponseDTO:

    container.session.override(session)
    ticket_comment_service: ITicketCommentService = (
        container.ticket_comment_service()
    )

    result = await ticket_comment_service.create(
        ticket_id=ticket_id,
        assignment_id=assignment_id,
        created_by=user.sub,
        payload=payload,
    )

    return result


@router.get(
    "/",
    response_model=list[TicketCommentResponseDTO],
)
async def get_by_ticket_id(
    ticket_id: str,
    session: AsyncSession = Depends(get_session),
    _: JWTPayload = Depends(get_current_user),
) -> list[TicketCommentResponseDTO]:

    container.session.override(session)
    ticket_comment_service: ITicketCommentService = (
        container.ticket_comment_service()
    )

    result = await ticket_comment_service.get_by_ticket_id(
        ticket_id=ticket_id,
    )

    return result


@router.get(
    "/assignment/{assignment_id}",
    response_model=list[TicketCommentResponseDTO],
)
async def get_by_assignment_id(
    assignment_id: str,
    session: AsyncSession = Depends(get_session),
    _: JWTPayload = Depends(get_current_user),
) -> list[TicketCommentResponseDTO]:

    container.session.override(session)
    ticket_comment_service: ITicketCommentService = (
        container.ticket_comment_service()
    )

    result = await ticket_comment_service.get_by_assignment_id(
        assignment_id=assignment_id,
    )

    return result


@router.get(
    "/{comment_id}",
    response_model=TicketCommentResponseDTO,
)
async def get_by_id(
    comment_id: str,
    session: AsyncSession = Depends(get_session),
    _: JWTPayload = Depends(get_current_user),
) -> TicketCommentResponseDTO:

    container.session.override(session)
    ticket_comment_service: ITicketCommentService = (
        container.ticket_comment_service()
    )

    result = await ticket_comment_service.get_by_id(
        comment_id=comment_id,
    )

    return result

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import session

from authentication.api.rest_api.v1.dependencies import authorization
from authentication.api.rest_api.v1.dependencies.authorization import require_roles
from authentication.api.rest_api.v1.dependencies.authentication import get_current_user

from authentication.application.dto.change_availability_dto import ChangeAvailabilityDTO
from authentication.application.dto.change_password_dto import ChangePasswordDTO
from authentication.application.dto.create_staff_dto import CreateStaffDTO
from authentication.application.dto.user_query_dto import UserQueryDTO
from authentication.application.dto.user_response_dto import UserResponseDTO
from authentication.application.dto.user_summary_dto import UserSummary
from authentication.application.dto.user_update_dto import UserUpdateDTO
from authentication.application.exceptions.user_exception import InvalidRequest
from authentication.application.shared.pagination_response import PaginatedResponse
from authentication.application.user import user_service
from authentication.application.shared.jwt_payload import JWTPayload


from authentication.infrastructure.persistence.sqlalchemy.database import get_session

from authentication.config.container import container

router = APIRouter()


@router.get("/me", response_model=UserResponseDTO)
async def me(user : JWTPayload = Depends(get_current_user), session : AsyncSession = Depends(get_session)) :

    container.session.override(session)
    user_service = container.user_service()

    result = await user_service.get_by_id(user_id=user.sub)
    return result

@router.get("/summary", response_model=UserSummary)
async def get_summary(session : AsyncSession = Depends(get_session)) :

    container.session.override(session)
    user_service = container.user_service()
    result = await user_service.get_summary()
    return result



@router.get("/{user_id}", response_model=UserResponseDTO)
async def get_by_id(user_id : str, session : AsyncSession = Depends(get_session)):
    container.session.override(session)
    user_service = container.user_service()

    result = await user_service.get_by_id(user_id=user_id)
    return result


@router.get("/", response_model=PaginatedResponse[UserResponseDTO])
async def get_all(query : Annotated[UserQueryDTO, Query()] ,session : AsyncSession = Depends(get_session)) : 
    container.session.override(session)
    user_service = container.user_service()

    result = await user_service.get_all(query=query)
    return result

@router.post("/", response_model=UserResponseDTO)
async def create_staff(payload : CreateStaffDTO, session : AsyncSession = Depends(get_session), _ = Depends(require_roles("admin"))) : 
    container.session.override(session)
    user_service = container.user_service()

    result = await user_service.create_staff(payload=payload)
    return result

@router.delete("/{user_id}", response_model=bool)
async def delete(user_id : str, session : AsyncSession = Depends(get_session), _ = Depends(require_roles("admin"))):
    container.session.override(session)
    user_service = container.user_service()

    result = await user_service.delete(user_id=user_id)
    return result

@router.patch("/{user_id}", response_model=UserResponseDTO)
async def update(user_id : str, payload : UserUpdateDTO, session : AsyncSession = Depends(get_session), user : JWTPayload = Depends(get_current_user)) : 

    if user.sub != user_id : 
        raise InvalidRequest("Can't change other's username")

    container.session.override(session)
    user_service = container.user_service()

    result = await user_service.update(payload=payload,user_id=user_id)
    return result

@router.patch("/{user_id}/change-password", response_model=UserResponseDTO)
async def change_password(user_id : str, payload : ChangePasswordDTO, session : AsyncSession = Depends(get_session), user : JWTPayload = Depends(get_current_user)) : 

    if user.sub != user_id : 
        raise InvalidRequest("Can't change other's password")

    container.session.override(session)
    user_service = container.user_service()

    result = await user_service.change_password(payload=payload,user_id=user_id)
    return result

@router.patch("/{user_id}/change-availability", response_model=UserResponseDTO)
async def change_availability(user_id : str, payload : ChangeAvailabilityDTO, session : AsyncSession = Depends(get_session), user : JWTPayload = Depends(get_current_user)) : 

    if user.sub != user_id : 
        raise InvalidRequest("Can't change other's password")

    container.session.override(session)
    user_service = container.user_service()

    result = await user_service.change_availability(payload=payload,user_id=user_id)
    return result


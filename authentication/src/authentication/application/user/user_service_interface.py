from abc import ABC, abstractmethod

from authentication.application.dto.change_availability_dto import ChangeAvailabilityDTO
from authentication.application.dto.change_password_dto import ChangePasswordDTO
from authentication.application.dto.create_staff_dto import CreateStaffDTO
from authentication.application.dto.user_query_dto import UserQueryDTO
from authentication.application.dto.user_response_dto import UserResponseDTO
from authentication.application.dto.user_summary_dto import UserSummary
from authentication.application.dto.user_update_dto import UserUpdateDTO
from authentication.application.shared.pagination_response import PaginatedResponse


class IUserService(ABC) : 

    @abstractmethod
    async def get_by_id(self, user_id: str) -> UserResponseDTO: 
        pass

    @abstractmethod
    async def get_all(self, query : UserQueryDTO) -> PaginatedResponse[UserResponseDTO]:
        pass

    @abstractmethod
    async def create_staff(self, payload : CreateStaffDTO) -> UserResponseDTO : pass 

    @abstractmethod
    async def delete(self, user_id : str) -> bool : pass

    @abstractmethod
    async def update(self, payload : UserUpdateDTO, user_id : str) -> UserResponseDTO: 
        pass

    @abstractmethod
    async def change_password(self, payload : ChangePasswordDTO, user_id : str) -> UserResponseDTO :
        pass

    @abstractmethod
    async def change_availability(self, payload : ChangeAvailabilityDTO, user_id : str) -> UserResponseDTO : 
        pass

    @abstractmethod
    async def get_summary(self) -> UserSummary : 
        pass

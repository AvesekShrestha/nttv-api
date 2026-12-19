from abc import ABC, abstractmethod

from ticket.application.assignment.dto.team_data_dto import TeamDetailResponseDTO
from ticket.application.assignment.dto.user_response_dto import UserResponseDTO
from ticket.application.ticket.dto.category_response_dto import CategoryResponseDTO

class IOrganizationClient(ABC):

    @abstractmethod
    async def get_teams_by_category(
        self,
        category_id: str,
    ) -> list[TeamDetailResponseDTO]:
        pass

    @abstractmethod
    async def get_teams_by_id(
            self,
            teams_ids : list[str]
    ) -> list[TeamDetailResponseDTO]: pass

    @abstractmethod
    async def get_user_by_id(self, user_id : str) -> UserResponseDTO : 
        pass

    @abstractmethod
    async def get_category_by_id(self, category_id : str) -> CategoryResponseDTO: 
        pass

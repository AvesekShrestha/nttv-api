from abc import ABC, abstractmethod
from fastapi import UploadFile

class IFileStorage(ABC):

    @abstractmethod
    async def save(self, file: UploadFile, ticket_id: str) -> str:
        pass

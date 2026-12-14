from uuid import uuid4
from pathlib import Path

from fastapi import UploadFile

from ticket.application.shared.file_storage_interface import IFileStorage


class LocalFileStorage(IFileStorage):

    def __init__(self, upload_dir: Path = Path("uploads")):
        self.upload_dir = upload_dir

    async def save(self, file: UploadFile, ticket_id: str) -> str:

        upload_dir = self.upload_dir / "tickets" / ticket_id
        upload_dir.mkdir(parents=True, exist_ok=True)

        extension = Path(file.filename or "").suffix
        filename = f"{uuid4()}{extension}"

        file_path = upload_dir / filename

        with file_path.open("xb") as buffer:
            while chunk := await file.read(1024 * 1024):
                buffer.write(chunk)

        return f"/static/uploads/tickets/{ticket_id}/{filename}"

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession

from authentication.domain.exceptions.session_exception import InvalidSession
from authentication.infrastructure.identity.jwt_generator import JWTGenerator
from authentication.infrastructure.persistence.sqlalchemy.repositories.session_repository import SessionRepository


class JWTAuthenticationMiddleware(BaseHTTPMiddleware):

    def __init__(
        self,
        app,
        jwt_generator: JWTGenerator,
        session_factory: async_sessionmaker[AsyncSession],
    ):
        super().__init__(app)
        self.jwt_generator = jwt_generator
        self.session_factory = session_factory

    async def dispatch(self, request: Request, call_next):

        authorization = request.headers.get("Authorization")

        if authorization:
            try:
                parts = authorization.split(" ", 1)

                if len(parts) != 2 or parts[0].lower() != "bearer":
                    return JSONResponse(
                        status_code=401,
                        content={"detail": "Invalid authorization header"},
                    )

                payload = await self.jwt_generator.verify(parts[1])

                async with self.session_factory() as db:

                    session_repository = SessionRepository(
                        session=db
                    )

                    session = await session_repository.get_by_id(
                        session_id=payload.sid
                    )

                    if session is None:
                        raise InvalidSession("Session does not exist")

                    session.validate()

                    if session.user_id != payload.sub:
                        raise InvalidSession(
                            "Session does not belong to this user"
                        )

                request.state.user = payload

            except InvalidSession as exc:
                return JSONResponse(
                    status_code=401,
                    content={"detail": str(exc)},
                )

        return await call_next(request)

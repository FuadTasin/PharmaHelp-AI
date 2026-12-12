from app.core.exceptions.errors import ConflictError, UnauthorizedError
from app.core.security import create_access_token, hash_password, verify_password
from app.modules.users.models import Role, User
from app.modules.users.repositories import UserRepository
from app.modules.users.schemas import TokenResponse, UserLogin, UserRegister


class UserService:
    def __init__(self, repo: UserRepository) -> None:
        self.repo = repo

    async def register(self, payload: UserRegister) -> User:
        normalized_email = payload.email.lower()
        existing = await self.repo.get_by_email(normalized_email)
        if existing is not None:
            raise ConflictError("A user with this email already exists.")

        user = User(
            email=normalized_email,
            full_name=payload.full_name,
            hashed_password=hash_password(payload.password),
            role=Role.STAFF,
        )
        return await self.repo.create(user)

    async def login(self, payload: UserLogin) -> TokenResponse:
        user = await self.repo.get_by_email(payload.email.lower())
        if (
            user is None
            or not user.is_active
            or not verify_password(payload.password, user.hashed_password)
        ):
            raise UnauthorizedError("Invalid email or password.")

        token = create_access_token(subject=str(user.id))
        return TokenResponse(access_token=token)
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.users import UserRepository

class AuthService:
    def __init__(self, db: Session):
        self.users = UserRepository(db)

    def register(self, email: str, full_name: str, password: str, role: str) -> User:
        if self.users.get_by_email(email):
            raise HTTPException(status_code=409, detail="Email already registered")
        user = User(email=email, full_name=full_name, hashed_password=hash_password(password), role=role)
        return self.users.create(user)

    def login(self, email: str, password: str) -> dict:
        user = self.users.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
        return {"access_token": create_access_token(user.id, user.role), "token_type": "bearer", "role": user.role}

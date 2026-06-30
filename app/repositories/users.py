from __future__ import annotations
from sqlalchemy import select
from app.models.user import User
from app.repositories.base import Repository

class UserRepository(Repository):
    def get_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.email == email))

    def create(self, user: User) -> User:
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

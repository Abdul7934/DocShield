from __future__ import annotations

from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.user import User


class UserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create_user(self, *, username: str, email: str, password: str, is_admin: bool = False) -> Optional[User]:
        """Create a new user with hashed password"""
        try:
            user = User(
                username=username,
                email=email,
                is_admin=is_admin
            )
            user.set_password(password)
            self.db.add(user)
            self.db.commit()
            self.db.refresh(user)
            return user
        except IntegrityError:
            self.db.rollback()
            return None

    def get_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        return self.db.query(User).filter(User.username == username).first()

    def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        return self.db.query(User).filter(User.email == email).first()

    def get_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID"""
        return self.db.get(User, user_id)

    def update_last_login(self, user_id: int) -> None:
        """Update user's last login timestamp"""
        from sqlalchemy.sql import func
        user = self.get_by_id(user_id)
        if user:
            user.last_login = func.now()
            self.db.commit()

    def authenticate(self, username: str, password: str) -> Optional[User]:
        """Authenticate user with username and password"""
        user = self.get_by_username(username)
        if user and user.is_active and user.check_password(password):
            self.update_last_login(user.id)
            return user
        return None

    def username_exists(self, username: str) -> bool:
        """Check if username already exists"""
        return self.db.query(User).filter(User.username == username).first() is not None

    def email_exists(self, email: str) -> bool:
        """Check if email already exists"""
        return self.db.query(User).filter(User.email == email).first() is not None 
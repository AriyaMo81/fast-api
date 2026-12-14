from sqlalchemy import Column, Integer, String, Boolean
from .database_test import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)

    first_name = Column(String(30), nullable=False)

    last_name = Column(String(30), nullable=False)

    title = Column(String(50), nullable=True)

    email = Column(String(50), unique=True, index=True, nullable=False)

    hashed_password = Column(String(255), nullable=False)

    is_active = Column(Boolean, default=True)

    def __repr__(self) -> str:
        fullname = f"{self.first_name} {self.last_name}"
        return f"User(id={self.id!r}, email={self.email!r}, fullname={fullname!r})"

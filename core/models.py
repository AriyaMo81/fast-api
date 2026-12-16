from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship

from .database_test import Base

# =====================================
# User Model
# =====================================


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    first_name = Column(String)
    last_name = Column(String)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)

    # One-to-Many: User -> Addresses
    addresses = relationship(
        "Address", back_populates="user", cascade="all, delete-orphan"
    )

    # One-to-One: User -> UserProfile
    profile = relationship(
        "UserProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )

    # One-to-Many: User -> Posts
    posts = relationship("Post", back_populates="user", cascade="all, delete-orphan")

    # One-to-Many: User -> Comments
    comments = relationship("Comment", back_populates="user")

    def __repr__(self):
        return f"<User(id={self.id}, name={self.first_name})>"


# =====================================
# Address Model
# =====================================


class Address(Base):
    __tablename__ = "addresses"

    id = Column(Integer, primary_key=True, index=True)

    city = Column(String)
    state = Column(String)
    zip_code = Column(String)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    user = relationship("User", back_populates="addresses")

    def __repr__(self):
        return f"<Address(id={self.id}, city={self.city})>"


# =====================================
# UserProfile Model
# =====================================


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)

    bio = Column(String)
    phone = Column(String)
    avatar = Column(String)

    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)

    user = relationship("User", back_populates="profile")

    def __repr__(self):
        return f"<UserProfile(id={self.id}, user_id={self.user_id})>"


# =====================================
# Post Model
# =====================================


class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String(200), nullable=False)

    content = Column(String, nullable=False)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    # Many-to-One: Post -> User
    user = relationship("User", back_populates="posts")

    # One-to-Many: Post -> Comments
    comments = relationship(
        "Comment", back_populates="post", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Post(id={self.id}, title={self.title})>"


# =====================================
# Comment Model
# Self-Referencing Relationship
# =====================================


class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)

    content = Column(String(5000), nullable=False)

    # Foreign Key -> User
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    # Foreign Key -> Post
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=False, index=True)

    # Self-Referencing Foreign Key
    parent_id = Column(Integer, ForeignKey("comments.id"), nullable=True, index=True)

    # Many-to-One: Comment -> User
    user = relationship("User", back_populates="comments")

    # Many-to-One: Comment -> Post
    post = relationship("Post", back_populates="comments")

    # Many-to-One: Comment -> Parent Comment
    parent = relationship("Comment", remote_side=[id], back_populates="replies")

    # One-to-Many: Comment -> Replies
    replies = relationship(
        "Comment",
        back_populates="parent",
        cascade="all, delete-orphan",
        order_by="Comment.id",
    )

    def __repr__(self):
        return (
            f"<Comment(id={self.id}, "
            f"post_id={self.post_id}, "
            f"parent_id={self.parent_id})>"
        )

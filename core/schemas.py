from pydantic import BaseModel, Field, ConfigDict, field_validator, field_serializer

# =====================================
# Person Schemas
# =====================================


class BasePersonSchema(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=2, max_length=100, description="Person's full name")

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str):

        value = " ".join(value.split())

        if not value:
            raise ValueError("Name cannot be empty")

        return value

    @field_serializer("*")
    def serialize_fields(self, value):

        if isinstance(value, str):
            return value[:1].upper() + value[1:]

        return value


class PersonCreateSchema(BasePersonSchema):
    pass


class PersonResponseSchema(BasePersonSchema):
    id: int


class PersonUpdateSchema(BasePersonSchema):
    pass


# =====================================
# Post Schemas
# =====================================


class PostBaseSchema(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=2, max_length=200)

    content: str = Field(min_length=1)


class PostCreateSchema(PostBaseSchema):

    user_id: int = Field(gt=0)


class PostResponseSchema(PostBaseSchema):

    id: int

    user_id: int

    model_config = ConfigDict(from_attributes=True)


# =====================================
# Comment Schemas
# =====================================


class CommentBaseSchema(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)

    content: str = Field(min_length=1, max_length=5000)

    @field_validator("content")
    @classmethod
    def validate_content(cls, value: str):

        value = value.strip()

        if not value:
            raise ValueError("Comment cannot be empty")

        return value


# Create Comment
class CommentCreateSchema(CommentBaseSchema):

    user_id: int = Field(gt=0)

    post_id: int = Field(gt=0)

    parent_id: int | None = Field(default=None, gt=0)


# Update Comment
class CommentUpdateSchema(CommentBaseSchema):
    pass


# Response Comment
class CommentResponseSchema(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int

    content: str

    user_id: int

    post_id: int

    parent_id: int | None

    # Recursive Schema
    replies: list["CommentResponseSchema"] = Field(default_factory=list)

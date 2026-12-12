from pydantic import BaseModel, Field, ConfigDict, field_validator


class BasePersonSchema(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=2, max_length=100, description="Person's full name")

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        # Normalize multiple spaces
        value = " ".join(value.split())

        if not value:
            raise ValueError("Name cannot be empty")

        return value


class PersonCreateSchema(BasePersonSchema):
    pass


class PersonResponseSchema(BasePersonSchema):
    id: int


class PersonUpdateSchema(BasePersonSchema):
    pass

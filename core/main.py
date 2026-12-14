from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import (
    FastAPI,
    Query,
    Path,
    Form,
    File,
    UploadFile,
    HTTPException,
    status,
)
from fastapi.responses import Response

from .schemas import PersonCreateSchema, PersonResponseSchema, PersonUpdateSchema

from typing import List

from .database_test import Base, engine
from . import models

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


# -------------------------
# Lifespan
# -------------------------


@asynccontextmanager
async def lifespan(app: FastAPI):

    Base.metadata.create_all(bind=engine)

    print("Application Started")

    app.state.message = "Hello FastAPI"

    yield

    print("Application Shutdown")


app = FastAPI(lifespan=lifespan)


# -------------------------
# Database (Temporary)
# -------------------------

users = [
    {"id": 1, "name": "Ali"},
    {"id": 2, "name": "Sara"},
    {"id": 3, "name": "Reza"},
    {"id": 4, "name": "Mohammad"},
    {"id": 5, "name": "Neda"},
    {"id": 6, "name": "Neda"},
]


# -------------------------
# Root
# -------------------------


@app.get("/", status_code=status.HTTP_202_ACCEPTED)
def root():
    return {"detail": "hello world"}


# -------------------------
# Get All Users
# -------------------------


@app.get("/names", response_model=List[PersonResponseSchema])
def get_users():
    return users


# -------------------------
# Search Users
# -------------------------


@app.get("/names/search", response_model=List[PersonResponseSchema])
def get_users_by_search(
    q: Annotated[
        str | None,
        Query(
            alias="search",
            title="Search",
            description="Search users by name",
            max_length=50,
        ),
    ] = None,
):
    if q:
        return [user for user in users if user["name"].lower() == q.lower()]

    return users


# -------------------------
# Get One User
# -------------------------


@app.get("/names/{name_id}", response_model=PersonResponseSchema)
def get_one_user(
    name_id: Annotated[
        int,
        Path(
            title="Get user by ID",
            description="Find user by ID",
        ),
    ],
):
    for user in users:
        if user["id"] == name_id:
            return user

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Object not found",
    )


# -------------------------
# Create User
# -------------------------


@app.post(
    "/names", status_code=status.HTTP_201_CREATED, response_model=PersonResponseSchema
)
def create_user(name: PersonCreateSchema):

    # Generate a unique ID
    new_id = (
        max(
            (user["id"] for user in users),
            default=0,
        )
        + 1
    )

    new_user = {
        "id": new_id,
        "name": name.name,
    }

    users.append(new_user)

    return new_user


# -------------------------
# Update User
# -------------------------


@app.put(
    "/names/{name_id}",
    status_code=status.HTTP_200_OK,
    response_model=PersonResponseSchema,
)
def update_user(person: PersonUpdateSchema, name_id: Annotated[int, Path()]):

    for user in users:
        if user["id"] == name_id:
            user["name"] = person
            return user

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Object not found",
    )


# -------------------------
# Delete User
# -------------------------


@app.delete(
    "/names/{name_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_user(name_id: int):

    for index, user in enumerate(users):
        if user["id"] == name_id:

            users.pop(index)

            return Response(status_code=status.HTTP_204_NO_CONTENT)

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Object not found",
    )


# -------------------------
# Upload Single File (bytes)
# -------------------------


@app.post(
    "/upload",
    status_code=status.HTTP_201_CREATED,
)
async def upload_file(
    file: Annotated[bytes, File()],
):

    if not file:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File is empty",
        )

    if len(file) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File is too large",
        )

    return {
        "detail": "File uploaded successfully",
        "file_size": len(file),
    }


# -------------------------
# Upload Single File (UploadFile)
# -------------------------


@app.post(
    "/upload/file",
    status_code=status.HTTP_201_CREATED,
)
async def upload_single_file(
    file: Annotated[UploadFile, File()],
):

    try:
        content = await file.read(MAX_FILE_SIZE + 1)

        if not content:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File is empty",
            )

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="File is too large",
            )

        return {
            "detail": "File uploaded successfully",
            "filename": file.filename,
            "content_type": file.content_type,
            "file_size": len(content),
        }

    finally:
        await file.close()


# -------------------------
# Upload Multiple Files
# -------------------------


@app.post(
    "/upload-multiple",
    status_code=status.HTTP_201_CREATED,
)
async def upload_multiple_files(
    files: Annotated[list[UploadFile], File()],
):

    result = []

    try:
        for file in files:

            content = await file.read(MAX_FILE_SIZE + 1)

            if not content:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"{file.filename} is empty",
                )

            if len(content) > MAX_FILE_SIZE:
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail=f"{file.filename} is too large",
                )

            result.append(
                {
                    "filename": file.filename,
                    "content_type": file.content_type,
                    "file_size": len(content),
                }
            )

        return {
            "detail": "Files uploaded successfully",
            "files": result,
        }

    finally:
        for file in files:
            await file.close()

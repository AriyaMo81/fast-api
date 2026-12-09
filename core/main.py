from typing import Annotated
from contextlib import asynccontextmanager
from fastapi import (
    FastAPI,
    Query,
    status,
    HTTPException,
    Path,
    Form,
    Body,
    File,
    UploadFile,
)
import random
from fastapi.responses import JSONResponse

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Application Started")
    app.state.message = "Hello FastAPI"
    yield
    print("Application Shutdown")


app = FastAPI(lifespan=lifespan)


users = [
    {"id": 1, "name": "Ali"},
    {"id": 2, "name": "Sara"},
    {"id": 3, "name": "Reza"},
    {"id": 4, "name": "Mohammad"},
    {"id": 5, "name": "Neda"},
    {"id": 6, "name": "Neda"},
]


@app.get("/")
def root():
    return JSONResponse(
        content={"detail": "hello world "}, status_code=status.HTTP_202_ACCEPTED
    )


@app.get("/names")
def get_users():
    return users


@app.get("/names/search")
def get_users_by_search(
    q: Annotated[
        str | None,
        Query(
            alias="search",
            title="search",
            description="for search",
            example="ariya",
            max_length=50,
        ),
    ] = None,
):
    if q:
        return [user for user in users if user["name"] == q]
    return users


@app.get("/names/{name_id}")
def get_one_user(
    name_id: int = Path(title="get user by id", description="find user by id")
):
    for user in users:
        if user["id"] == name_id:
            return user

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail="object not found"
    )


@app.post("/names", status_code=status.HTTP_201_CREATED)
def create_user(name: str = Body(embed=True)):
    name_obj = {"id": random.randint(6, 100), "name": name}

    users.append(name_obj)

    return name_obj


@app.put("/names/{name_id}", status_code=status.HTTP_200_OK)
def update_user(name_id: int = Path(), name: str = Form()):
    for user in users:
        if user["id"] == name_id:
            user["name"] = name
            return name
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail="object not found"
    )


@app.delete("/names/{name_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(name_id: int):
    for user in users:
        if user["id"] == name_id:
            users.remove(user)
            return JSONResponse(
                content={"detail": "object remove"},
                status_code=status.HTTP_204_NO_CONTENT,
            )

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail="object not found"
    )


# 1. Upload single file using File (bytes)
@app.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_file(file: bytes = File(...)):

    if not file:
        return JSONResponse(
            content={"detail": "File is empty"}, status_code=status.HTTP_400_BAD_REQUEST
        )

    if len(file) > MAX_FILE_SIZE:
        return JSONResponse(
            content={"detail": "File is too large"},
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
        )

    return JSONResponse(
        content={"detail": "File uploaded successfully", "file_size": len(file)},
        status_code=status.HTTP_201_CREATED,
    )


# 2. Upload single file using UploadFile
@app.post("/upload/file", status_code=status.HTTP_201_CREATED)
async def upload_single_file(file: UploadFile = File(...)):

    try:
        content = await file.read(MAX_FILE_SIZE + 1)

        if not content:
            return JSONResponse(
                content={"detail": "File is empty"},
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        if len(content) > MAX_FILE_SIZE:
            return JSONResponse(
                content={"detail": "File is too large"},
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            )

        return JSONResponse(
            content={
                "detail": "File uploaded successfully",
                "filename": file.filename,
                "content_type": file.content_type,
                "file_size": len(content),
            },
            status_code=status.HTTP_201_CREATED,
        )

    finally:
        await file.close()


# 3. Upload multiple files using UploadFile
@app.post("/upload-multiple", status_code=status.HTTP_201_CREATED)
async def upload_multiple_files(files: list[UploadFile] = File(...)):

    result = []

    try:
        for file in files:

            content = await file.read(MAX_FILE_SIZE + 1)

            if not content:
                return JSONResponse(
                    content={"detail": f"{file.filename} is empty"},
                    status_code=status.HTTP_400_BAD_REQUEST,
                )

            if len(content) > MAX_FILE_SIZE:
                return JSONResponse(
                    content={"detail": f"{file.filename} is too large"},
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                )

            result.append(
                {
                    "filename": file.filename,
                    "content_type": file.content_type,
                    "file_size": len(content),
                }
            )

        return JSONResponse(
            content={"detail": "Files uploaded successfully", "files": result},
            status_code=status.HTTP_201_CREATED,
        )

    finally:
        for file in files:
            await file.close()

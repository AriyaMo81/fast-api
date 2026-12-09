from typing import Annotated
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

app = FastAPI()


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


@app.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_file_bytes(file: bytes = File(...)):

    if not file:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="File is empty"
        )

    if len(file) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File is too large",
        )

    return {"detail": "File uploaded successfully", "file_size": len(file)}


@app.post("/upload/file", status_code=status.HTTP_201_CREATED)
async def upload_single_file(file: UploadFile = File(...)):

    try:
        content = await file.read(5 * 1024 * 1024 + 1)

        if not content:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="File is empty"
            )

        if len(content) > 5 * 1024 * 1024:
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


@app.post("/upload-multiple", status_code=status.HTTP_201_CREATED)
async def upload_multiple_files(files: list[UploadFile] = File(...)):

    result = []

    try:
        for file in files:

            content = await file.read(5 * 1024 * 1024 + 1)

            if not content:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"{file.filename} is empty",
                )

            if len(content) > 5 * 1024 * 1024:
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

        return {"detail": "Files uploaded successfully", "files": result}

    finally:
        for file in files:
            await file.close()

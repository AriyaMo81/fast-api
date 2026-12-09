from typing import Annotated
from fastapi import FastAPI, Query, status, HTTPException, Path, Form, Body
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
    name_obj = {"id": random.randint(6, 100), "name": name, "age": age}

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

from fastapi import FastAPI

app = FastAPI()


users = [
    {"id": 1, "name": "Ali"},
    {"id": 2, "name": "Sara"},
    {"id": 3, "name": "Reza"},
    {"id": 4, "name": "Mohammad"},
    {"id": 5, "name": "Neda"},
]


@app.get("/")
def root():
    return {"message": "Hello World"}


@app.get("/names")
def get_names():
    return users


@app.get("/names/{name_id}")
def get_one_user(name_id: int):
    for user in users:
        if user["id"] == name_id:
            return user
    return {"detail": "user not found"}

from app import database, models
from .routers import auth, car, reservation, user, roles
from fastapi.middleware.cors import CORSMiddleware
from . import logging_setup
from .routers import password_otp

models.Base.metadata.create_all(bind=database.engine)

app = logging_setup.app

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "Author": "Mazen Ahmed Haroon",
        "Nickname": "M4ZiX",
        "Links": {
            "Website": "https://m4zix.github.io/",
            "LinkedIn": "https://www.linkedin.com/in/mazenahmedharoon/",
            "Email": "mazen.ahmed.haroon@gmail.com",
        },
    }


app.include_router(auth.router)
app.include_router(password_otp.router)
app.include_router(user.router)
app.include_router(car.router)
app.include_router(reservation.router)
app.include_router(roles.router)

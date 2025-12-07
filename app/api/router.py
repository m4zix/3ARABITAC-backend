from fastapi import FastAPI
from app.api.v1 import auth, user, car, reservation, roles, m4zix, password_otp


def include_all_routers(app: FastAPI):
    app.include_router(m4zix.router)
    app.include_router(auth.router)
    app.include_router(user.router)
    app.include_router(password_otp.router)
    app.include_router(car.router)
    app.include_router(reservation.router)
    app.include_router(roles.router)

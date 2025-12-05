from app.core import logging_setup
from app.api.v1 import auth, user, car, reservation, roles

app = logging_setup.app


app.include_router(auth.router)
app.include_router(user.router)
app.include_router(car.router)
app.include_router(reservation.router)
app.include_router(roles.router)



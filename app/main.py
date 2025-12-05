from fastapi import FastAPI
from app.core.logging_setup import LoggingMiddleware
from app.middlewares.cors import setup_cors
from app.events.startup import setup_startup_events
from app.api.v1 import auth, user, car, reservation, roles, m4zix, password_otp


def create_app() -> FastAPI:
    app = FastAPI(title="3ARABITAC API")

    # Logging
    app.add_middleware(LoggingMiddleware)

    # Middlewares
    setup_cors(app)

    # Events (startup)
    setup_startup_events(app)

    # Routers
    app.include_router(m4zix.router)
    app.include_router(auth.router)
    app.include_router(user.router)
    app.include_router(password_otp.router)
    app.include_router(car.router)
    app.include_router(reservation.router)
    app.include_router(roles.router)

    return app


app = create_app()

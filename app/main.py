from fastapi import FastAPI

# from app.core.logging_setup import LoggingMiddleware
from app.api.router import include_all_routers
from app.middlewares.cors import setup_cors
from app.events.startup import setup_startup_events


def create_app() -> FastAPI:
    app = FastAPI(title="3ARABITAC API")

    # Logging
    # app.add_middleware(LoggingMiddleware)

    # Middlewares
    setup_cors(app)

    # Events (startup)
    setup_startup_events(app)

    # Routers
    include_all_routers(app)
    return app


app = create_app()

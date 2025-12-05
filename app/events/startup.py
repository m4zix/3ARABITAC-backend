from app.db.init_db import init_db


def setup_startup_events(app):
    @app.on_event("startup")
    def on_startup():
        init_db()

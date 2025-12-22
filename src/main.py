from fastapi import FastAPI
from src.api.v1.routes import auth,payslips,policies,ask_ai,rbac
from src.database.base import Base
from src.database.session import engine,get_db
from src.core.config import settings
from src.middleware.logging_middleware import LoggingMiddleware
from dotenv import load_dotenv
load_dotenv()
def create_app():
    app = FastAPI(title=settings.PROJECT_NAME)

   
    Base.metadata.create_all(bind=engine)

    app.add_middleware(LoggingMiddleware)
    app.include_router(auth.router)
    app.include_router(payslips.router)
    app.include_router(policies.router)
    app.include_router(ask_ai.router)
    app.include_router(rbac.router)




    return app

app = create_app()

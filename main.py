"""
Application entrypoint. Wires together the FastAPI app, model registry
(needed so SQLAlchemy can resolve cross-module foreign keys), and routers.
"""
from fastapi import FastAPI

from app.config.settings import settings

# --- Model registry -----------------------------------------------------
from app.modules.auth.model import User, RefreshToken  # noqa: F401
from app.modules.company.models import Company  # noqa: F401
from app.modules.leads.model import Lead  # noqa: F401

# --- Routers --------------------------------------------------------------
from app.modules.auth.router import router as auth_router
from app.modules.leads.router import router as leads_router
from app.api.routes import router as playground_router
from app.api.memory_routes import router as memory_playground_router

app = FastAPI(title=settings.APP_NAME, debug=settings.DEBUG)

app.include_router(auth_router, prefix=settings.API_V1_PREFIX)
app.include_router(leads_router, prefix=settings.API_V1_PREFIX)
app.include_router(playground_router, prefix=settings.API_V1_PREFIX)
app.include_router(memory_playground_router, prefix=settings.API_V1_PREFIX)
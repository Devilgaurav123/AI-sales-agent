from fastapi import FastAPI

from app.config.settings import settings

app=FastAPI();

from app.modules.auth.router import router as auth_router
app.include_router(auth_router, prefix=settings.API_V1_PREFIX)
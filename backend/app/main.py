from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import router as api_router
from app.bot.router import router as bot_router
from app.config import settings

app = FastAPI(title="Minería de Opiniones API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(bot_router)
app.include_router(api_router)

if settings.enable_simulador:
    from app.simulador.router import router as simulador_router

    app.include_router(simulador_router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}

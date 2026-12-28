from fastapi import FastAPI

from app.api import health, isochrone

app = FastAPI(
    title="Mapdrid API",
    description="Isócronas de Madrid a partir de una matriz de tiempos precalculada.",
    version="0.1.0",
)
app.include_router(health.router)
app.include_router(isochrone.router)

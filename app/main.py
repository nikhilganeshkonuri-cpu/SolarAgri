import asyncio
import contextlib
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import advisory, agrivoltaics, dashboard, robots, sensors
from app.core.config import settings
from app.core.database import Base, SessionLocal, engine
from app.iot.mqtt_service import mqtt_bridge
from app.services.simulator import seed_initial_data, tick_simulation


async def _simulation_loop() -> None:
    while True:
        await asyncio.sleep(settings.SIMULATION_INTERVAL_SECONDS)
        db = SessionLocal()
        try:
            tick_simulation(db)
        finally:
            db.close()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_initial_data(db)
    finally:
        db.close()

    mqtt_bridge.start()
    sim_task = asyncio.create_task(_simulation_loop()) if settings.SIMULATION_MODE else None
    try:
        yield
    finally:
        if sim_task:
            sim_task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await sim_task
        mqtt_bridge.stop()


app = FastAPI(
    title=settings.APP_NAME,
    description=settings.APP_TAGLINE,
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(dashboard.router, prefix=settings.API_V1_PREFIX)
app.include_router(agrivoltaics.router, prefix=settings.API_V1_PREFIX)
app.include_router(robots.router, prefix=settings.API_V1_PREFIX)
app.include_router(advisory.router, prefix=settings.API_V1_PREFIX)
app.include_router(sensors.router, prefix=settings.API_V1_PREFIX)


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "simulation_mode": settings.SIMULATION_MODE,
        "hardware_bridge_enabled": settings.HARDWARE_BRIDGE_ENABLED,
    }

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import asyncio

from app.config import get_settings
from app.db import init_db
from app.routes import prices, strategies, portfolio, scenarios
from app.services.prices import price_service

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await init_db()
    # Start price polling task
    price_task = asyncio.create_task(price_service.start_polling())
    yield
    # Shutdown
    price_service.stop_polling()
    price_task.cancel()
    try:
        await price_task
    except asyncio.CancelledError:
        pass


app = FastAPI(
    title=settings.app_name,
    description="Paper trading simulator for GMX perpetuals on XRP/USD",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(prices.router, prefix="/api/prices", tags=["Prices"])
app.include_router(strategies.router, prefix="/api/strategies", tags=["Strategies"])
app.include_router(scenarios.router, prefix="/api/scenarios", tags=["Scenarios"])
app.include_router(portfolio.router, prefix="/api/portfolio", tags=["Portfolio"])


@app.get("/")
async def root():
    return {
        "name": settings.app_name,
        "version": "1.0.0",
        "status": "running",
        "default_capital": settings.default_capital,
        "max_leverage": settings.max_leverage,
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}




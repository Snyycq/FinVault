from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from backend.config import settings
from backend.database import init_db, engine
from backend.api import auth, wealth, income, expense, dashboard, ai, settings as settings_api, category
from backend.migrate_v2 import migrate_v2
from backend.migrate_v3 import migrate_v3


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    Path("data").mkdir(exist_ok=True)
    await init_db()
    async with engine.begin() as conn:
        await migrate_v2(conn)
        await migrate_v3(conn)
    yield
    # Shutdown


app = FastAPI(
    title="FinVault",
    version="1.0.0",
    description="智能财务管理系统",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://192.168.31.192:8765",
        "http://192.168.31.192:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(wealth.router, prefix="/api/wealth", tags=["wealth"])
app.include_router(income.router, prefix="/api/income", tags=["income"])
app.include_router(expense.router, prefix="/api/expense", tags=["expense"])
app.include_router(category.router, prefix="/api/categories", tags=["categories"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"])
app.include_router(ai.router, prefix="/api/ai", tags=["ai"])
app.include_router(settings_api.router, prefix="/api/settings", tags=["settings"])

# Serve frontend build in production
frontend_dist = Path("frontend/dist")
if frontend_dist.exists():
    app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="frontend")

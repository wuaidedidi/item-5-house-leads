import logging
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sqlalchemy import text

from app.api.router import all_routers
from app.core.config import settings
from app.core.errors import register_exception_handlers, success_response
from app.db.base import Base
from app.db.session import engine, session_scope, wait_for_database
from app.models import entities  # noqa: F401
from app.services.seed import ensure_seed_data
from app.services.workflow import ensure_admin_account


PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_DIST = PROJECT_ROOT / "frontend" / "dist"


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)
logger = logging.getLogger("house-leads")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("等待数据库可用...")
    wait_for_database()
    Base.metadata.create_all(bind=engine)
    logger.info("数据库连接正常，准备初始化数据...")
    with session_scope() as session:
        ensure_admin_account(session)
        ensure_seed_data(session)
    logger.info("初始化完成")
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)
register_exception_handlers(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for router in all_routers:
    app.include_router(router, prefix="/api")


@app.get("/")
def root():
    index_file = FRONTEND_DIST / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return success_response({"service": settings.app_name})


@app.get("/health")
def health():
    return success_response({"status": "ok"})


@app.get("/{full_path:path}")
def spa(full_path: str):
    if full_path.startswith("api"):
        raise HTTPException(status_code=404, detail="Not Found")
    if not FRONTEND_DIST.exists():
        return success_response({"service": settings.app_name})
    target = FRONTEND_DIST / full_path
    if target.is_file():
        return FileResponse(target)
    index_file = FRONTEND_DIST / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return success_response({"service": settings.app_name})

import sys
from pathlib import Path

# 把 backend 目录放进模块搜索路径：无论从项目根、PyCharm 还是任意目录启动，都能找到 models/routers
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

import models  # noqa: F401  确保所有模型完成注册
from config import settings
from database import engine, Base, SessionLocal
from routers import user, station, pile, order, fault, favorite, admin, stats, support
from services.scheduler_service import start_scheduler
from services.seed_service import ensure_columns, seed

# 上传文件存放目录（头像等）
UPLOAD_DIR = BASE_DIR / "uploads"


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1) 建表（新表）+ 补列（老表幂等 ALTER）
    Base.metadata.create_all(bind=engine)
    ensure_columns(engine)

    # 2) 灌初始数据：管理员、规则、站点桩位、系统设置
    db = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()

    # 3) 启动订单超时扫描定时任务
    scheduler = start_scheduler()
    yield
    scheduler.shutdown(wait=False)


app = FastAPI(title="共享充电桩预约调度系统后端", version="1.1.0", lifespan=lifespan)

# 允许前端 5174 直连；走 vite 代理时其实用不到，但留着方便联调
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 上传的头像等静态文件对外可访问
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

app.include_router(user.router)
app.include_router(station.router)
app.include_router(pile.router)
app.include_router(order.router)
app.include_router(fault.router)
app.include_router(favorite.router)
app.include_router(admin.router)
app.include_router(stats.router)
app.include_router(support.router)


@app.get("/")
def index():
    return {"msg": "充电桩后端服务正常运行", "doc": "/docs"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=settings.APP_HOST, port=settings.APP_PORT, reload=True)

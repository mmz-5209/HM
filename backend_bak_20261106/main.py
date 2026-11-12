from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import settings
from database import engine, Base
from routers import user, station, order, fault, admin, stats
from services.scheduler_service import start_scheduler

# 建表
Base.metadata.create_all(bind=engine)

app = FastAPI(title="充电桩预约系统后端", version="1.0.0")

# 跨域配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(user.router, prefix="/user", tags=["用户端"])
app.include_router(station.router, prefix="/station", tags=["充电站"])
app.include_router(order.router, prefix="/order", tags=["订单"])
app.include_router(fault.router, prefix="/fault", tags=["故障报修"])
app.include_router(admin.router, prefix="/admin", tags=["管理端"])
app.include_router(stats.router, prefix="/stats", tags=["数据统计"])

# 启动定时任务
@app.on_event("startup")
def startup_event():
    start_scheduler()
    # 初始化默认数据
    from services.init_service import init_default_data
    init_default_data()

@app.get("/", summary="健康检查")
def health():
    return {"msg": "充电桩后端服务正常运行"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=settings.APP_HOST, port=settings.APP_PORT, reload=True)

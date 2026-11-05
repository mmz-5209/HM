from fastapi import FastAPI
from database import engine, Base
from routers import user, station, pile, order, fault, admin, stats
from services.scheduler_service import start_scheduler
from config import settings

Base.metadata.create_all(bind=engine)

app = FastAPI(title="充电桩预约调度系统后端")

app.include_router(user.router)
app.include_router(station.router)
app.include_router(pile.router)
app.include_router(order.router)
app.include_router(fault.router)
app.include_router(admin.router)
app.include_router(stats.router)

scheduler = start_scheduler()

@app.get("/")
def index():
    return {"msg":"充电桩后端服务正常运行", "doc":"/docs"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=settings.APP_HOST, port=settings.APP_PORT, reload=True)

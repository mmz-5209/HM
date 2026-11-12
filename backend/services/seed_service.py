"""启动时自动补字段 + 灌初始数据，保证前端一打开就有内容可看"""
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from models.admin import Admin
from models.user import User
from models.station import Station
from models.pile import Pile
from models.rule_config import RuleConfig
from models.system_config import SystemConfig


def ensure_columns(engine):
    """老库里已有表结构，create_all 不会补列，这里做幂等的 ALTER。
    MySQL 的 ADD COLUMN 不支持 IF NOT EXISTS，所以先查 information_schema。"""
    insp = inspect(engine)
    tables = insp.get_table_names()

    def add_column(table: str, column: str, ddl: str):
        if table not in tables:
            return
        cols = {c["name"] for c in insp.get_columns(table)}
        if column in cols:
            return
        with engine.begin() as conn:
            conn.execute(text(f"ALTER TABLE `{table}` ADD COLUMN {ddl}"))

    add_column("users", "username", "`username` VARCHAR(50) NULL")
    add_column("users", "password_hash", "`password_hash` VARCHAR(255) NULL")
    add_column("users", "carbon_points", "`carbon_points` INT DEFAULT 0")
    add_column("fault_tickets", "type", "`type` VARCHAR(50) DEFAULT '设备故障'")
    add_column("rule_config", "min_charge_duration", "`min_charge_duration` INT DEFAULT 15")
    add_column("rule_config", "refund_enable", "`refund_enable` INT DEFAULT 1")


def seed(db: Session):
    """幂等初始化：只在缺数据时插入"""
    # 管理员
    if not db.query(Admin).first():
        db.add(Admin(username="admin", password_hash="123456", role="super", status=1))
        db.commit()

    # 规则配置
    if not db.query(RuleConfig).first():
        db.add(RuleConfig(
            arrive_buffer=15, arrive_timeout=10, leave_buffer=10,
            min_charge_duration=15, occupy_price=0.5, cancel_rate=0.1, refund_enable=1,
        ))
        db.commit()

    # 站点 + 桩位（数据和前端原来的 mock 对齐，方便对照）
    if not db.query(Station).first():
        stations = [
            {
                "name": "渝北中央公园充电站", "address": "重庆市渝北区中央公园",
                "piles": 8, "prefix": "A", "type": "快充", "power": 60.0, "price": 1.2,
            },
            {
                "name": "沙坪坝三峡广场站", "address": "重庆市沙坪坝区三峡广场",
                "piles": 12, "prefix": "B", "type": "慢充", "power": 7.0, "price": 1.0,
            },
            {
                "name": "江北观音桥站", "address": "重庆市江北区观音桥",
                "piles": 10, "prefix": "C", "type": "快充", "power": 120.0, "price": 1.5,
            },
        ]
        for s in stations:
            station = Station(
                name=s["name"], address=s["address"], lng=106.55, lat=29.56,
                open_time="00:00-24:00", status=1,
            )
            db.add(station)
            db.commit()
            db.refresh(station)
            for i in range(1, s["piles"] + 1):
                db.add(Pile(
                    station_id=station.id,
                    device_no=f"{s['prefix']}{i:02d}",
                    pile_type=s["type"],
                    power=s["power"],
                    price=s["price"],
                    # 第 3 个站点全部占满，用来演示“已满”状态
                    status=1 if (s["prefix"] == "C" and i <= 6) else 0,
                ))
            db.commit()

    # 系统设置
    if not db.query(SystemConfig).first():
        for k, v in {
            "systemName": "共享充电桩预约系统",
            "servicePhone": "400-123-4567",
            "defaultPrice": "1.2",
            "timeoutMinute": "30",
            "enableRegister": "1",
            "orderNotice": "1",
            "faultNotice": "1",
            "balanceNotice": "1",
        }.items():
            db.add(SystemConfig(key=k, value=v))
        db.commit()

    # 体验账号：手机号登录用，直接给余额和积分。
    # 不存在就建一个，已存在但余额为 0 也补上，保证首页数据卡片不是一片空白。
    demo = db.query(User).filter(User.phone == "13800138000").first()
    if not demo:
        demo = User(phone="13800138000", nickname="体验用户", balance=200.5, carbon_points=100, status=1)
        db.add(demo)
        db.commit()
    elif (demo.balance or 0) == 0:
        demo.balance = 200.5
        demo.carbon_points = demo.carbon_points or 100
        db.commit()

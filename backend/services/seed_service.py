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
    add_column("chat_sessions", "rating", "`rating` INT NULL")
    add_column("chat_sessions", "rating_comment", "`rating_comment` VARCHAR(255) NULL")
    add_column("user_notices", "type", "`type` VARCHAR(20) DEFAULT 'system'")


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

    # 站点 + 桩位：重庆主城真实地标充电站
    if not db.query(Station).first():
        seed_stations = [
            {
                "name": "渝北中央公园充电站", "address": "重庆市渝北区中央公园东路（中央公园生态停车场）",
                "lng": 106.5838, "lat": 29.7165, "open_time": "00:00-24:00",
                "piles": [("快充", 60.0, 1.2, 8, "A")],
            },
            {
                "name": "沙坪坝三峡广场充电站", "address": "重庆市沙坪坝区小新街83号 三峡广场地下停车场",
                "lng": 106.4624, "lat": 29.5571, "open_time": "00:00-24:00",
                "piles": [("慢充", 7.0, 1.0, 12, "B")],
            },
            {
                "name": "江北观音桥充电站", "address": "重庆市江北区观音桥步行街 北城天街停车场",
                "lng": 106.5348, "lat": 29.5730, "open_time": "00:00-24:00",
                "piles": [("快充", 120.0, 1.5, 10, "C")],
            },
            {
                "name": "巴南数智能产业园充电站", "address": "重庆市巴南区石桂大道9号 重庆数智能产业园停车场",
                "lng": 106.6150, "lat": 29.3956, "open_time": "00:00-24:00",
                "piles": [("快充", 60.0, 1.2, 1, "D")],
            },
            {
                "name": "渝中解放碑充电站", "address": "重庆市渝中区解放碑 临江门地下停车场",
                "lng": 106.5770, "lat": 29.5573, "open_time": "00:00-24:00",
                "piles": [("快充", 60.0, 1.3, 4, "E"), ("慢充", 7.0, 0.9, 2, "ES")],
            },
            {
                "name": "南岸南坪充电站", "address": "重庆市南岸区南坪西路 协信星光时代广场停车场",
                "lng": 106.5672, "lat": 29.5250, "open_time": "00:00-24:00",
                "piles": [("快充", 60.0, 1.2, 4, "F")],
            },
            {
                "name": "九龙坡杨家坪充电站", "address": "重庆市九龙坡区杨家坪步行街 西郊支路停车场",
                "lng": 106.5103, "lat": 29.5063, "open_time": "00:00-24:00",
                "piles": [("快充", 60.0, 1.2, 3, "G"), ("慢充", 7.0, 1.0, 2, "GS")],
            },
        ]
        for s in seed_stations:
            station = Station(
                name=s["name"], address=s["address"], lng=s["lng"], lat=s["lat"],
                open_time=s["open_time"], status=1,
            )
            db.add(station)
            db.commit()
            db.refresh(station)
            for ptype, power, price, count, prefix in s["piles"]:
                for i in range(1, count + 1):
                    db.add(Pile(
                        station_id=station.id,
                        device_no=f"{prefix}{i:02d}",
                        pile_type=ptype,
                        power=power,
                        price=price,
                        status=0,
                    ))
            db.commit()

    # 系统设置
    if not db.query(SystemConfig).first():
        for k, v in {
            "systemName": "共享充电桩预约调度系统",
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
    else:
        # 老库里的旧名称升级为当前系统名
        legacy_names = {"充电桩系统", "共享充电桩系统", "共享充电桩预约系统",
                        "充电桩预约系统", "充电桩预约调度系统"}
        name_row = db.query(SystemConfig).filter(SystemConfig.key == "systemName").first()
        if name_row and name_row.value in legacy_names:
            name_row.value = "共享充电桩预约调度系统"
            db.commit()

    # 已有订单但桩位状态还是旧值时，启动时对齐一次
    from services import pile_service
    pile_service.sync_pile_statuses(db)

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

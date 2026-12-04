# 统一在这里导入所有模型，保证 Base.metadata.create_all 能建出全部表
from models.admin import Admin
from models.user import User
from models.station import Station
from models.pile import Pile
from models.order import Order
from models.fault import FaultTicket
from models.rule_config import RuleConfig
from models.vehicle import Vehicle
from models.favorite import Favorite
from models.recharge import RechargeRecord
from models.system_config import SystemConfig
from models.notice import Notification
from models.chat import ChatSession, ChatMessage
from models.user_notice import UserNotice
from models.point_exchange import PointExchange

__all__ = [
    "Admin", "User", "Station", "Pile", "Order", "FaultTicket",
    "RuleConfig", "Vehicle", "Favorite", "RechargeRecord", "SystemConfig",
    "Notification", "ChatSession", "ChatMessage", "UserNotice", "PointExchange",
]

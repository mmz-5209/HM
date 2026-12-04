from sqlalchemy.orm import Session
from models.user import User
from models.point_exchange import PointExchange
from utils.response import ok, fail
from services.serial import fmt_dt


# 可兑换目录：课程演示项，balance 直接充入余额，coupon 为优惠券（仅记录）
POINT_ITEMS = [
    {
        "code": "cash5", "name": "5元充电抵扣券", "desc": "兑换后直接充入账户余额",
        "cost": 50, "rewardType": "balance", "rewardValue": "5元", "rewardAmount": 5.0,
    },
    {
        "code": "cash10", "name": "10元充电抵扣券", "desc": "兑换后直接充入账户余额",
        "cost": 100, "rewardType": "balance", "rewardValue": "10元", "rewardAmount": 10.0,
    },
    {
        "code": "coupon_free", "name": "免预约手续费券", "desc": "下次预约免收预约手续费",
        "cost": 200, "rewardType": "coupon", "rewardValue": "1张", "rewardAmount": 0.0,
    },
]


def _serialize_record(r: PointExchange):
    return {
        "id": r.id,
        "itemName": r.item_name,
        "costPoints": r.cost_points,
        "rewardType": r.reward_type,
        "rewardValue": r.reward_value,
        "createTime": fmt_dt(r.create_time),
    }


def get_points(user: User, db: Session):
    """积分页：当前积分、余额、可兑换目录（带是否足够）、兑换记录"""
    records = (db.query(PointExchange)
               .filter(PointExchange.user_id == user.id)
               .order_by(PointExchange.id.desc()).all())
    items = [{
        "code": it["code"],
        "name": it["name"],
        "desc": it["desc"],
        "cost": it["cost"],
        "rewardType": it["rewardType"],
        "rewardValue": it["rewardValue"],
        "enough": (user.carbon_points or 0) >= it["cost"],
    } for it in POINT_ITEMS]
    return ok({
        "carbonPoints": user.carbon_points or 0,
        "balance": round(user.balance or 0, 2),
        "items": items,
        "records": [_serialize_record(r) for r in records],
    })


def exchange(user: User, code: str, db: Session):
    """兑换：校验积分 -> 扣积分 -> 发奖励 -> 记流水"""
    item = next((it for it in POINT_ITEMS if it["code"] == code), None)
    if not item:
        return fail("兑换项不存在")
    if (user.carbon_points or 0) < item["cost"]:
        return fail("积分不足，无法兑换")

    user.carbon_points = (user.carbon_points or 0) - item["cost"]
    if item["rewardType"] == "balance":
        user.balance = round((user.balance or 0) + item["rewardAmount"], 2)

    record = PointExchange(
        user_id=user.id,
        item_code=item["code"],
        item_name=item["name"],
        cost_points=item["cost"],
        reward_type=item["rewardType"],
        reward_value=item["rewardValue"],
    )
    db.add(record)
    db.commit()
    db.refresh(user)
    return ok({
        "carbonPoints": user.carbon_points,
        "balance": round(user.balance or 0, 2),
    }, f"已兑换：{item['name']}")

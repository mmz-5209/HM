"""管理端站内通知：新订单 / 新工单 / 用户咨询"""
from sqlalchemy.orm import Session
from models.notice import Notification
from services.serial import fmt_dt
from utils.response import ok


def create(db: Session, ntype: str, title: str, content: str, ref_id: int | None = None):
    n = Notification(type=ntype, title=title, content=content, ref_id=ref_id, is_read=0)
    db.add(n)
    db.commit()
    return n


def list_notices(db: Session, limit: int = 20):
    rows = db.query(Notification) \
        .order_by(Notification.create_time.desc()).limit(limit).all()
    items = [_serialize(n) for n in rows]
    unread = db.query(Notification).filter(Notification.is_read == 0).count()
    return ok({"list": items, "unread": unread})


def unread_count(db: Session):
    return ok({"unread": db.query(Notification).filter(Notification.is_read == 0).count()})


def mark_all_read(db: Session):
    db.query(Notification).filter(Notification.is_read == 0).update({"is_read": 1})
    db.commit()
    return ok()


def mark_read(notice_id: int, db: Session):
    n = db.query(Notification).filter(Notification.id == notice_id).first()
    if n:
        n.is_read = 1
        db.commit()
    return ok()


def _serialize(n: Notification):
    return {
        "id": n.id,
        "type": n.type,
        "title": n.title,
        "content": n.content,
        "refId": n.ref_id,
        "isRead": n.is_read,
        "createTime": fmt_dt(n.create_time),
    }

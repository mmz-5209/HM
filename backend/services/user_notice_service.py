"""用户侧站内通知"""
from sqlalchemy.orm import Session
from models.user_notice import UserNotice
from services.serial import fmt_dt
from utils.response import ok, fail


def create(db: Session, user_id: int, ntype: str, title: str, content: str,
           ref_id: int | None = None, ref_type: str = "order"):
    if not user_id:
        return
    n = UserNotice(
        user_id=user_id, type=ntype, title=title, content=content,
        ref_id=ref_id, ref_type=ref_type, is_read=0,
    )
    db.add(n)
    db.commit()
    return n


def list_for_user(user, db: Session):
    if not user:
        return fail("请先登录", 401)
    rows = db.query(UserNotice).filter(UserNotice.user_id == user.id) \
        .order_by(UserNotice.create_time.desc()).limit(30).all()
    items = [_serialize(n) for n in rows]
    unread = db.query(UserNotice) \
        .filter(UserNotice.user_id == user.id, UserNotice.is_read == 0).count()
    return ok({"list": items, "unread": unread})


def unread_count(user, db: Session):
    if not user:
        return fail("请先登录", 401)
    return ok({"unread": db.query(UserNotice)
               .filter(UserNotice.user_id == user.id, UserNotice.is_read == 0).count()})


def mark_all_read(user, db: Session):
    if not user:
        return fail("请先登录", 401)
    db.query(UserNotice) \
        .filter(UserNotice.user_id == user.id, UserNotice.is_read == 0) \
        .update({"is_read": 1})
    db.commit()
    return ok()


def mark_read(user, notice_id: int, db: Session):
    if not user:
        return fail("请先登录", 401)
    n = db.query(UserNotice) \
        .filter(UserNotice.id == notice_id, UserNotice.user_id == user.id).first()
    if n:
        n.is_read = 1
        db.commit()
    return ok()


def _serialize(n: UserNotice):
    return {
        "id": n.id,
        "type": n.type,
        "title": n.title,
        "content": n.content,
        "refId": n.ref_id,
        "refType": n.ref_type,
        "isRead": n.is_read,
        "createTime": fmt_dt(n.create_time),
    }

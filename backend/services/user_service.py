from sqlalchemy.orm import Session
from models.user import User
from schemas.user import UserLogin

def login(req: UserLogin, db: Session):
    # 模拟验证码，真实项目从redis取
    if req.code != "123456":
        return {"code":400,"msg":"验证码错误"}
    user = db.query(User).filter(User.phone == req.phone).first()
    if not user:
        user = User(phone=req.phone, nickname="新用户")
        db.add(user)
        db.commit()
        db.refresh(user)
    return {"code":200,"msg":"登录成功","data":{"user_id":user.id,"phone":user.phone,"nickname":user.nickname,"balance":user.balance}}

def get_user_by_id(uid:int, db:Session):
    return db.query(User).filter(User.id == uid).first()

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from database import Base
from datetime import datetime


class ChatSession(Base):
    """客服会话：ai 机器人接待 / human 人工接待 / closed 已结束"""
    __tablename__ = "chat_sessions"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    status = Column(String(20), default="ai")
    last_msg = Column(String(2000), default="")
    last_time = Column(DateTime, default=datetime.now)
    unread_admin = Column(Integer, default=0)
    unread_user = Column(Integer, default=0)
    # 用户结束会话后的评分（1-5 星）与评语
    rating = Column(Integer, nullable=True)
    rating_comment = Column(String(255), nullable=True)
    create_time = Column(DateTime, default=datetime.now)


class ChatMessage(Base):
    """会话消息：user 用户 / admin 客服 / ai 机器人"""
    __tablename__ = "chat_messages"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("chat_sessions.id"))
    sender = Column(String(10), default="user")
    content = Column(String(2000))
    create_time = Column(DateTime, default=datetime.now)

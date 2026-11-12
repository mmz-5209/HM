import random
import hashlib


def generate_6pwd() -> str:
    """生成6位预约核销密码"""
    return f"{random.randint(100000, 999999)}"


def hash_password(raw: str) -> str:
    """课程项目用的简单哈希，生产环境建议换 bcrypt"""
    return hashlib.sha256(f"charging::{raw}".encode("utf-8")).hexdigest()


def check_password(raw: str, stored: str) -> bool:
    if not stored:
        return False
    # 兼容老数据：老 admins 表里直接存的明文密码
    return stored == raw or stored == hash_password(raw)

from pydantic_settings import BaseSettings
from dotenv import load_dotenv
import os
from pathlib import Path

# 显式指定 .env 的位置，避免因工作目录不同（比如在项目根运行 main.py）读不到配置
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

class Settings(BaseSettings):
    """读取 .env 配置；全部给默认值，避免某个变量缺失导致启动崩溃"""
    DB_HOST: str = os.getenv("DB_HOST", "127.0.0.1")
    DB_PORT: int = int(os.getenv("DB_PORT", "3306"))
    DB_USER: str = os.getenv("DB_USER", "root")
    DB_PASS: str = os.getenv("DB_PASS", "")
    DB_NAME: str = os.getenv("DB_NAME", "charging_db")

    REDIS_HOST: str = os.getenv("REDIS_HOST", "127.0.0.1")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", "6379"))
    REDIS_DB: int = int(os.getenv("REDIS_DB", "0"))

    APP_HOST: str = os.getenv("APP_HOST", "127.0.0.1")
    APP_PORT: int = int(os.getenv("APP_PORT", "8000"))

    # 大模型（OpenAI 兼容协议）客服；LLM_API_KEY 留空时回退关键词规则话术
    # 默认智谱 GLM-4.7-Flash（长期免费），可换 DeepSeek 等其他兼容厂商
    LLM_API_KEY: str = os.getenv("LLM_API_KEY", "")
    LLM_BASE_URL: str = os.getenv("LLM_BASE_URL", "https://open.bigmodel.cn/api/paas/v4")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "glm-4-flash")
    # 单次请求超时（秒）；演示场景宁可快速失败兜底，也不要长时间卡住
    LLM_TIMEOUT: int = int(os.getenv("LLM_TIMEOUT", "12"))
    # 模型接口报错（限流/5xx/超时）时的额外重试次数
    LLM_MAX_RETRIES: int = int(os.getenv("LLM_MAX_RETRIES", "1"))

settings = Settings()

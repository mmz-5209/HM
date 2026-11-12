import redis
from config import settings
try:
    redis_client = redis.Redis(
        host=settings.REDIS_HOST,
        port=settings.REDIS_PORT,
        db=settings.REDIS_DB,
        decode_responses=True
    )
    redis_client.ping()
except Exception:
    # 无redis时模拟，不中断程序
    class MockRedis:
        def __init__(self):
            self.cache = {}
        def set(self, k,v,ex=None):
            self.cache[k]=v
        def get(self,k):
            return self.cache.get(k)
        def delete(self,k):
            self.cache.pop(k,None)
    redis_client = MockRedis()

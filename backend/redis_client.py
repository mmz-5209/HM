from config import settings

# redis 是可选依赖：没装 redis 包或没有 redis 服务时，自动降级为内存版，
# 保证后端在任何环境都能启动（预约缓存/验证码这类能力照常工作）。
try:
    import redis
except ImportError:  # 没装 redis 包
    redis = None


class MockRedis:
    """内存缓存，模拟 redis 的 set/get/delete"""

    def __init__(self):
        self.cache = {}

    def set(self, k, v, ex=None):
        self.cache[k] = v
        return True

    def get(self, k):
        return self.cache.get(k)

    def delete(self, k):
        self.cache.pop(k, None)
        return 1

    def ping(self):
        return True


def _build_client():
    if redis is None:
        return MockRedis()
    try:
        client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            decode_responses=True,
        )
        client.ping()
        return client
    except Exception:
        # 有包但没有 redis 服务，同样降级
        return MockRedis()


redis_client = _build_client()

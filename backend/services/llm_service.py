"""大模型调用适配层（兼容 OpenAI /chat/completions 协议）。

演示稳定性设计：
- 全部走后端 .env 配置，API Key 不进前端、不写死在代码里；
- 仅用 Python 标准库 urllib，不额外安装 requests/openai 等依赖；
- 超时偏短，模型接口限流 / 5xx / 网络抖动时额外重试一次，仍失败则抛异常，
  由上层 chat_service 回退到关键词规则话术，保证客服面板始终能应答；
- 对返回内容做清洗与空值校验，避免把空串、乱码或控制字符写进会话。
"""
import json
import re
import time
import urllib.request
import urllib.error

from config import settings


# 客服人设与回答边界：围绕本共享充电桩预约调度系统，简洁、礼貌，不编造规则
SYSTEM_PROMPT = (
    "你是共享充电桩预约调度系统的在线客服「小充」，通过网页与用户对话。\n"
    "你的职责：解答充电站与桩位查询、预约下单、核销启动充电、费用与计费、"
    "故障报修、退款取消、碳积分等问题，帮助用户完成操作。\n"
    "回答要求：\n"
    "1. 语言简洁、口语化，一次只讲重点，必要时分点；\n"
    "2. 只依据共享充电桩预约调度系统的常见业务作答，不要编造具体站点地址、单价、"
    "活动规则；不确定时如实说明，并引导用户到对应页面查看或申请人工；\n"
    "3. 与充电业务无关的闲聊，礼貌地把话题拉回充电服务；\n"
    "4. 用户情绪不满或问题复杂（投诉、退款纠纷、长时间未处理）时，主动提示可输入"
    "「转人工」接入人工客服。"
)

# 历史上下文最多保留的对话条数（一问一答算 2 条）
MAX_HISTORY = 12
# 回复纯文本长度上限（超过截断，避免写库超长）
REPLY_LIMIT = 500

_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
_ZERO_WIDTH_RE = re.compile(r"[\u200b-\u200d\u2060\ufeff]")


def llm_enabled() -> bool:
    """是否已配置大模型 Key（未配置时上层直接走规则兜底）"""
    return bool(settings.LLM_API_KEY.strip())


def _clean(text: str) -> str:
    """清洗模型回复：去控制字符 / 零宽字符 / markdown 粗体符号，收敛空白"""
    if not text:
        return ""
    text = _CONTROL_RE.sub("", text)
    text = _ZERO_WIDTH_RE.sub("", text)
    text = text.replace("**", "")
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _post_once(url: str, payload: dict) -> dict:
    """发起一次 HTTP 请求并解析 JSON，任何异常都向上抛由调用方决定是否重试"""
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Authorization": f"Bearer {settings.LLM_API_KEY.strip()}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=settings.LLM_TIMEOUT) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _is_retryable(exc: Exception) -> bool:
    """仅对限流、服务端错误、网络/超时类错误重试；参数类 4xx 不重试"""
    if isinstance(exc, urllib.error.HTTPError):
        return exc.code == 429 or exc.code >= 500
    return isinstance(exc, (urllib.error.URLError, TimeoutError, OSError, RuntimeError))


def chat(history: list[dict], system: str = SYSTEM_PROMPT) -> str:
    """调用大模型，返回清洗后的纯文本回复。

    :param history: 对话历史，格式 [{"role": "user"/"assistant", "content": str}]，
                    最新一条为当前用户提问；
    :param system: 系统人设提示词；
    :raises RuntimeError: 未配置 Key、网络/超时、HTTP 错误、返回为空或格式异常时抛出。
    """
    if not llm_enabled():
        raise RuntimeError("LLM_API_KEY 未配置")

    history = (history or [])[-MAX_HISTORY:]
    messages = [{"role": "system", "content": system}] + history
    payload = {
        "model": settings.LLM_MODEL,
        "messages": messages,
        # 演示场景求稳：低温让回答更确定，避免跑题；限制生成长度以缩短等待
        "temperature": 0.35,
        "max_tokens": 256,
        "stream": False,
    }
    url = settings.LLM_BASE_URL.rstrip("/") + "/chat/completions"

    max_attempt = 1 + max(0, settings.LLM_MAX_RETRIES)
    last_exc: Exception | None = None

    for attempt in range(max_attempt):
        try:
            data = _post_once(url, payload)
            choices = data.get("choices") or []
            message = (choices[0].get("message") or {}) if choices else {}
            content = message.get("content")
            content = _clean(content or "")
            if not content:
                raise RuntimeError("大模型返回内容为空")
            return content[:REPLY_LIMIT]
        except Exception as exc:  # noqa: BLE001 —— 统一判定是否重试
            last_exc = exc
            if attempt < max_attempt - 1 and _is_retryable(exc):
                time.sleep(0.8)
                continue
            raise RuntimeError(str(exc)) from exc

    # 理论上不会走到这里
    raise RuntimeError(f"大模型调用失败: {last_exc}")

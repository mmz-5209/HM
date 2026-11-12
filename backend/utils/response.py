"""统一响应结构：{code, msg, data}，前端 request 拦截器直接拿 res 判断 code"""


def ok(data=None, msg="操作成功"):
    return {"code": 200, "msg": msg, "data": data}


def fail(msg="操作失败", code=400):
    return {"code": code, "msg": msg, "data": None}

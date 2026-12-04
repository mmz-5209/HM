# 运行说明（前后端已接通）

本次由助手直接落盘并已验证跑通，不需要再手动粘贴代码。

## 一、启动方式

后端（必须先启动）：



```
cd /d D:\hyh.mmz\backend
D:\python\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

也可以直接 `python main.py`（用的是 .env 里的 APP\_HOST/APP\_PORT，默认 127.0.0.1:8000，带热重载）。

前端：



```
cd /d D:\hyh.mmz\front
npm run dev
```

浏览器打开 [http://localhost:5174](http://localhost:5174) 。

前端通过 `vite.config.js` 的 `/api` 代理转到 `http://127.0.0.1:8000`，所以后端必须开着。

## 二、测试账号



| 角色       | 账号                       | 说明                          |
| -------- | ------------------------ | --------------------------- |
| 用户（短信登录） | 13800138000 + 验证码 123456 | 不存在会自动注册，已预置余额 200.5、积分 100 |
| 用户（账号密码） | test01 / 123456          | 也可自己注册新账号                   |
| 管理员      | admin / 123456           | 后台 8 个菜单                    |

## 三、这次改了什么



1. **后端整体重写**：`routers/` 9 个 + `services/` 12 个，所有接口统一返回 `{code, msg, data}`；启动时自动建表、补列、灌初始数据（3 个站点 30 个桩位、规则、系统设置）。

2. **前端接入层**：新增 `src/api/index.js`，11 个用户端页面 + 9 个管理端页面全部改为调用真实接口，不再用假数据。

3. **鉴权字段对齐**（关键）：后端按 `Authorization` 头里的手机号认用户，原 `src/utils/request.js` 只发 `user-phone`，会 “登录了却查不到用户”。现已改为同时发 `Authorization` 和 `user-phone`。

4. **修掉两个接口 bug**：

* 报修提交原来只返回 `ticketId`，前端要显示 `ticketNo`，会弹 “工单号 undefined”；现在返回完整工单。

* 后台工单列表默认传 `status=all`，原来被当成真实状态过滤，页面空白；现在 `all` 表示不过滤。

1. **redis 改为可选依赖**：没装 `redis` 包或没有 redis 服务时自动降级为内存缓存，避免一启动就 `ModuleNotFoundError`。

## 四、自检清单（均已实测）



* [x] `D:\python\python.exe` 启动后端成功，`/station/list` 返回 3 个站点

* [x] `localhost:5173` 页面 200，`localhost:5173/api/station/list` 返回真实 JSON（代理通）

* [x] `npm run build` 通过，1700 个模块、20 个页面无编译错误

* [x] 浏览器实测：短信登录 → 首页（余额 182.5 / 积分 110/24 个空闲桩）→ 预约生成订单与密码 → 订单详情

* [x] 浏览器实测：管理端登录 → 看板（用户 / 桩位 / 今日订单 / 营收 / 7 日趋势）→ 8 个菜单页面全部有数据

* [x] 接口闭环：预约 → 核销 → 结束结算（退余款、+10 积分）→ 取消退款 → 充值 → 报修 → 后台处理工单

## 五、回滚

重写前的后端完整副本在 `D:\hyh.mmz\backend_bak_20261106`，需要时整个目录替换回去即可。

## 六、PyCharm 标红与端口冲突（重要）



1. 像 `from database import Base` 这种 import 出现黄色下划线、右上角红色数字角标，是 **IDE 静态检查不认路径**，不是程序运行报错。

   已把 `.idea/hyh.mmz.iml` 里的 `backend` 标记为源码根（Sources Root）。

   生效方法：`File → Reload Project from Disk`，或直接重启 PyCharm。

   手动做法：右键 `backend` 文件夹 → `Mark Directory as` → `Sources Root`。

2. 运行 `main.py` 时报 `ERROR: [WinError 10013] 以一种访问权限不允许的方式做了一个访问套接字的尝试`（或 `address already in use`），

   说明 8000 端口已经被占用（通常是因为已经有一份后端在跑）。先双击项目根目录的 `停止服务.bat`，再在 PyCharm 里运行。

3. 一键启停脚本：

* `启动服务.bat`：同时启动后端（8000）与前端（5174），会弹出两个最小化窗口，关掉窗口即停止。

* `停止服务.bat`：释放 8000 与 5174 端口。

1. 后端的 `main.py` 已做了路径兜底（启动时把 `backend` 目录加入 `sys.path`），`config.py` 也显式读取 `backend/.env`，

   所以无论在项目根、还是在 PyCharm 里直接点运行，都能正常加载模块和数据库配置。
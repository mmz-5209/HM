# 共享充电桩预约调度系统 · 微信小程序（uni-app Vue3）

基于 uni-app（Vue3 + Vite）的微信小程序工程，后端复用现有 FastAPI 服务，前端由原 Element Plus 网页迁移重写。

## 技术栈

- uni-app Vue3 + Vite 5.2.8
- Vue 3.4.21
- 请求封装：`src/utils/request.js`（替代网页端 axios）
- 登录态：`src/utils/auth.js`（用户态 `userPhone` / 管理员态 `adminToken` 分存）
- 接口封装：`src/api/index.js`

## 目录结构

```
src/
├── pages/            # 页面（用户端 + 管理端）
│   ├── login/        # 用户登录（账号密码 / 短信验证码）
│   ├── register/     # 注册
│   ├── home/         # 首页
│   ├── station/      # 充电站列表、地图
│   ├── reserve/      # 预约充电
│   ├── order/         # 订单列表、详情
│   ├── record/       # 充电记录
│   ├── recharge/     # 充值记录
│   ├── fault/        # 故障报修
│   ├── favorite/     # 我的收藏
│   ├── points/       # 积分兑换
│   ├── profile/      # 个人中心
│   └── admin/        # 管理端 12 个页面
├── components/       # 公共组件
├── api/index.js      # 业务接口
├── utils/            # request / auth
├── App.vue
├── main.js
├── pages.json        # 页面路由 + TabBar
├── manifest.json     # 小程序应用配置
└── uni.scss          # 主题变量
```

## 开发命令

```bash
# 编译微信小程序（产物在 dist/build/mp-weixin）
npm run build:mp-weixin

# 监听编译微信小程序（开发时实时生成）
npm run dev:mp-weixin

# H5 预览
npm run dev:h5
```

## 导入微信开发者工具

1. 先执行 `npm run build:mp-weixin`（或 `npm run dev:mp-weixin` 监听）。
2. 打开微信开发者工具 → 导入项目 → 选择目录 `dist/build/mp-weixin`。
3. 填入小程序 AppID（演示可用测试号）。
4. 开发阶段在开发者工具「详情 → 本地设置」勾选「不校验合法域名」，即可连接本地后端。

## 后端地址

接口基址在 `src/utils/request.js` 的 `BASE_URL`，开发期默认 `http://127.0.0.1:8000`。
上线前需改为已备案的 HTTPS 域名。

## 迁移进度

- [x] 工程骨架、依赖、请求/鉴权/接口封装
- [x] 登录页（账号密码 + 短信验证码 + 管理员入口）
- [x] 注册页
- [x] 首页（统计卡、附近站点、最近预约、快捷入口）
- [x] 用户端：站点列表、地图、预约、订单列表/详情、记录、充值、报修、收藏、积分、个人中心、在线客服
- [x] 管理端：看板、用户、站点、桩位、空闲桩位、订单、工单、客服、财务、规则、设置

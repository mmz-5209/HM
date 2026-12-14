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
│   ├── station/      # 充电站列表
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

1. 先执行 `npm run build:mp-weixin`。
2. 打开微信开发者工具 → 导入项目 → 选择项目根目录 `D:\hyh.mmz`（根 `project.config.json` 已指向最新产物）。
3. 填入小程序 AppID（已配置为 `wxb59ff74d880e9ae9`；若换用自己的小程序，需同步改 `src/manifest.json` 和根目录 `project.config.json` 的 appid）。
4. 开发阶段在开发者工具「详情 → 本地设置」勾选「不校验合法域名」，即可连接本地后端。
5. 真机预览时，在小程序「我的 → 接口地址设置」把地址改为电脑局域网 IP，并让后端以 `--host 0.0.0.0` 启动。
6. 正式给外部用户使用时，必须用公网 HTTPS 地址（如内网穿透 / 已备案域名），并在微信公众平台配置 request 合法域名；局域网 IP 在正式版会被拦截。

## 后端地址

接口基址统一由 `src/config.js` 管理，默认 `http://172.20.10.4:8000`（真机调试用的手机热点地址，需按你的实际网络环境修改）。
可在小程序「我的 → 接口地址设置」（管理端看板右上角也有入口）切换为局域网地址或已备案 HTTPS 域名；上传头像、报修图片会自动使用同一地址。

## 迁移进度

- [x] 工程骨架、依赖、请求/鉴权/接口封装
- [x] 登录页（账号密码 + 短信验证码 + 管理员入口）
- [x] 注册页
- [x] 首页（统计卡、附近站点、最近预约、快捷入口）
- [x] 用户端：站点列表、预约、订单列表/详情、记录、充值、报修、收藏、积分、个人中心、在线客服
- [x] 管理端：看板、用户、站点、桩位、空闲桩位、订单、工单、客服、财务、规则、设置

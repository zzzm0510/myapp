# 前端开发说明

## 技术栈

| 能力 | 选型 |
|---|---|
| 框架 | uni-app CLI + Vue 3 + Vite |
| 语言 | TypeScript |
| 状态管理 | Pinia |
| UI 组件库 | @wot-ui/ui（easycom 自动引入 `wd-*` 组件） |
| 规范 | ESLint 10 + Prettier |

目标平台为微信小程序（mp-weixin），AppID 配置在 `src/manifest.json` 的 `mp-weixin.appid`。

## 目录结构

```
frontend/
├─ src/
│  ├─ api/            # 接口模块，按后端路由拆分
│  ├─ config/         # 环境配置（baseURL、超时）
│  ├─ pages/          # 页面，路由在 pages.json 注册
│  ├─ static/         # 静态资源
│  ├─ store/          # Pinia store
│  ├─ types/          # TypeScript 类型
│  ├─ utils/          # request 封装、通用工具
│  ├─ App.vue
│  ├─ main.ts
│  ├─ manifest.json
│  ├─ pages.json
│  └─ uni.scss
├─ index.html
├─ package.json
├─ tsconfig.json
├─ vite.config.ts
├─ eslint.config.mjs
└─ .prettierrc.json
```

## 常用命令

```powershell
cd d:\project\myapp\frontend

npm install                 # 安装依赖
npm run dev:mp-weixin       # 开发编译（监听），产物在 dist/dev/mp-weixin
npm run build:mp-weixin     # 生产编译，产物在 dist/build/mp-weixin
npm run type-check          # vue-tsc 类型检查
npm run lint                # ESLint
npm run format              # Prettier 格式化
npm run dev:h5              # H5 调试（可选）
```

运行到微信开发者工具：先执行 `npm run dev:mp-weixin`，再用微信开发者工具导入 `frontend/dist/dev/mp-weixin`。HBuilderX 也可导入该 CLI 工程，但运行与构建以 npm 脚本为准。

## 环境配置

`src/config/env.ts` 维护开发 / 生产环境的 `baseURL`：

- 开发环境：`http://127.0.0.1:8008`
- 生产环境：替换为已备案的 HTTPS 域名

本地调试需在微信开发者工具「详情 → 本地设置」勾选“不校验合法域名”。真机调试不能用 `127.0.0.1`，需改成局域网 IP 或内网穿透地址。

## 请求封装

统一使用 `src/utils/request.ts`：

- 自动拼接 `baseURL`，统一 `/api` 前缀
- 自动注入 `Authorization: Bearer <token>`
- 统一解包后端 `{ code, message, data }`，只返回 `data`
- 401 清除 token 并跳转登录页
- 请求失败统一 toast，可用 `showError: false` 关闭

```ts
import { request } from '@/utils/request'

export function getHealth() {
  return request<{ status: string }>({ url: '/api/health', auth: false })
}
```

## 状态管理

登录态在 `src/store/user.ts`：

- `token` 持久化在 `uni.storage`（key：`myapp_token`）
- `user` 保存当前用户信息
- `login()`：`uni.login` 取 code → `POST /api/auth/login` → 存 token
- `fetchMe()`：`GET /api/auth/me`
- `logout()`：清空 token 与用户信息

## 后端接口

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/health` | 健康检查（含数据库连通） |
| POST | `/api/auth/login` | 微信登录，body `{ code }`，返回 `{ token, user }` |
| GET | `/api/auth/me` | 当前用户信息，需要 Bearer token |

后端 `.env` 必须配置 `WX_APPID`、`WX_SECRET`、`JWT_SECRET`。AppSecret 只放后端，禁止写入前端代码或提交到 Git。

## 页面

| 页面 | 路径 | 说明 |
|---|---|---|
| 首页 | `pages/index/index` | 后端健康检查、快速入口 |
| 我的 | `pages/mine/mine` | 登录态、用户信息、退出登录 |
| 登录 | `pages/login/login` | 微信一键登录 |

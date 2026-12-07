---
name: myapp-dev
description: myapp 微信小程序项目的开发规范与常用命令。涉及 uni-app 前端、Python/FastAPI 后端、MySQL 本地数据库，以及运行调试、环境配置、接口联调和 Git 操作时使用。
---

# myapp 项目开发指南

## 项目概览

前后端分离的微信小程序项目，仓库根目录 `d:\project\myapp`。

- 前端：`frontend/`（uni-app CLI + Vite + Vue3 + TypeScript）
- 后端：`backend/`（FastAPI）
- 文档：`docs/`

## 技术栈

| 层 | 技术 | 说明 |
|---|---|---|
| 前端 | uni-app CLI + Vue 3 + TypeScript | Vite 工程，源码在 `frontend/src/`，目标平台 mp-weixin |
| 状态管理 | Pinia | `src/store/` |
| UI 组件库 | @wot-ui/ui | easycom 自动引入 `wd-*` 组件 |
| 规范 | ESLint 10 + Prettier | `eslint.config.mjs`、`.prettierrc.json` |
| 后端 | Python 3.12 + FastAPI + SQLAlchemy + Alembic | 虚拟环境 `backend/.venv` |
| 数据库 | MySQL 8.4.9 | 本地 `127.0.0.1:3306`，库名 `myapp` |
| 工具 | 微信开发者工具、MySQL Workbench、Postman | |

小程序 AppID 配置在 `frontend/src/manifest.json` 的 `mp-weixin.appid`（`wx6dec87ede61f6980`）。

## 目录结构

```
myapp/
├─ frontend/                 # uni-app CLI 前端
│  ├─ src/
│  │  ├─ api/                # 接口模块
│  │  ├─ config/             # 环境配置
│  │  ├─ pages/              # 页面，路由在 pages.json 注册
│  │  ├─ static/             # 静态资源
│  │  ├─ store/              # Pinia store
│  │  ├─ types/              # TS 类型
│  │  ├─ utils/              # request 封装、通用工具
│  │  ├─ App.vue
│  │  ├─ main.ts
│  │  ├─ manifest.json
│  │  ├─ pages.json
│  │  └─ uni.scss
│  ├─ package.json
│  ├─ tsconfig.json
│  ├─ vite.config.ts
│  └─ dist/                  # 编译产物（不提交）
├─ backend/                  # Python 后端
│  ├─ .venv/                 # 虚拟环境（不提交）
│  ├─ app/
│  │  ├─ api/                # 路由（health、auth）
│  │  ├─ models/             # SQLAlchemy 模型
│  │  ├─ schemas/            # Pydantic 模型
│  │  ├─ services/           # 业务服务（微信 code2session）
│  │  ├─ config.py           # 配置
│  │  ├─ db.py               # 数据库会话
│  │  ├─ security.py         # JWT
│  │  └─ main.py
│  ├─ alembic/               # 数据库迁移
│  ├─ .env                   # 本地配置（不提交）
│  └─ requirements.txt
├─ docs/development/         # 开发文档
└─ .trae/skills/             # 项目级 skill
```

## 本地环境

- Python：`py -V`（3.12.10），解释器在 `C:\Users\Administrator\AppData\Local\Programs\Python\Python312`
- 后端虚拟环境：`backend\.venv\Scripts\Activate.ps1`
- Node：v26.x，npm 11.x
- MySQL 服务名：`MySQL84`，`Get-Service MySQL84` 查看状态，`net start MySQL84` 启动
- 后端配置在 `backend/.env`：`DATABASE_URL`、`DB_*`、`WX_APPID`、`WX_SECRET`、`JWT_SECRET`、`JWT_EXPIRE_MINUTES`
- **`.env` 禁止提交**，已被 `backend/.gitignore` 排除
- `WX_SECRET` 需在微信公众平台获取；`JWT_SECRET` 为随机长字符串

## 常用命令

```powershell
# 前端
cd d:\project\myapp\frontend
npm install
npm run dev:mp-weixin     # 开发编译，产物 dist/dev/mp-weixin
npm run build:mp-weixin   # 生产编译，产物 dist/build/mp-weixin
npm run type-check        # vue-tsc 类型检查
npm run lint              # ESLint
npm run format            # Prettier

# 后端
d:\project\myapp\backend\.venv\Scripts\Activate.ps1
python -m app.main
# 或
uvicorn app.main:app --reload --host 127.0.0.1 --port 8008

# 数据库迁移
python -m alembic upgrade head

# 登录数据库（密码见 backend/.env）
mysql -u myapp -p myapp
```

> 注意：本机 8000、8001 被另一个项目（Cable-layingRobot 的 umi dev 服务）占用，后端统一使用 8008。

前端运行方式：执行 `npm run dev:mp-weixin` 后，用微信开发者工具导入 `frontend/dist/dev/mp-weixin`。首次需在微信开发者工具「设置 → 安全设置」开启服务端口，并在开发者工具中勾选「不校验合法域名」。

## 开发约定

- 前端请求统一走 `src/utils/request.ts`，baseURL 在 `src/config/env.ts` 区分开发/生产，自动注入 token、统一解包 `{code,message,data}`、处理 401
- 接口模块放 `src/api/`，按后端路由拆分；状态用 Pinia，放 `src/store/`
- UI 使用 `@wot-ui/ui`，直接在页面写 `wd-*` 组件，无需 import（pages.json easycom）
- 线上接口必须是 HTTPS 且域名已备案；本地调试可勾选「不校验合法域名」，真机调试需用局域网 IP 或内网穿透
- 后端接口统一 `/api` 前缀，成功返回 `{ code, message, data }`，异常也由全局处理器返回同结构
- 微信登录流程：前端 `uni.login` 取 code → `POST /api/auth/login` → 后端调 `code2session` 换 openid → 签发 JWT
- AppSecret、数据库密码、JWT 密钥只放后端 `.env`，绝不写进前端代码
- 数据库表用 SQLAlchemy 模型定义，用 Alembic 做迁移，不手工改表结构
- 页面路由统一在 `src/pages.json` 注册，静态资源放 `src/static/`

## Git

- 远程仓库：`https://github.com/zzzm0510/myapp.git`，主分支 `main`
- 提交前确认 `.env`、`.venv/`、`node_modules/`、`dist/`、`unpackage/` 未被跟踪
- 本地与远程同步：`git push origin main`

---
name: myapp-dev
description: myapp 微信小程序项目的开发规范与常用命令。涉及 uni-app 前端、Python/FastAPI 后端、MySQL 本地数据库，以及运行调试、环境配置、接口联调和 Git 操作时使用。
---

# myapp 项目开发指南

## 项目概览

前后端分离的微信小程序项目，仓库根目录 `d:\project\myapp`。

- 前端：`frontend/`
- 后端：`backend/`
- 文档：`docs/`

## 技术栈

| 层 | 技术 | 说明 |
|---|---|---|
| 前端 | uni-app + Vue 3 | HBuilderX 工程，无 package.json，目标平台 mp-weixin |
| 后端 | Python 3.12 | 虚拟环境 `backend/.venv`，已装 pymysql、cryptography |
| 后端框架 | FastAPI + SQLAlchemy + Alembic | 规划中，尚未搭建 |
| 数据库 | MySQL 8.4.9 | 本地 `127.0.0.1:3306`，库名 `myapp` |
| 工具 | 微信开发者工具、MySQL Workbench、Postman | |

小程序 AppID 配置在 `frontend/manifest.json` 的 `mp-weixin.appid`。

## 目录结构

```
myapp/
├─ frontend/                 # uni-app 前端
│  ├─ pages/                 # 页面，路由在 pages.json 注册
│  ├─ static/                # 静态资源
│  ├─ App.vue
│  ├─ main.js
│  ├─ manifest.json          # 应用配置、小程序 appid
│  ├─ pages.json            # 页面路由、tabBar、全局样式
│  └─ uni.scss               # 全局样式变量
├─ backend/                  # Python 后端
│  ├─ .venv/                 # 虚拟环境（不提交）
│  ├─ .env                   # 本地配置（不提交）
│  └─ .gitignore
├─ docs/
│  ├─ skills/
│  ├─ requirements/
│  └─ development/
└─ .trae/skills/             # 项目级 skill
```

## 本地环境

- Python：`py -V`（3.12.10），解释器在 `C:\Users\Administrator\AppData\Local\Programs\Python\Python312`
- 后端虚拟环境：`backend\.venv\Scripts\Activate.ps1`
- MySQL 服务名：`MySQL84`，`Get-Service MySQL84` 查看状态，`net start MySQL84` 启动
- 数据库配置在 `backend/.env`：`DATABASE_URL`、`DB_USER`、`DB_PASSWORD`、`MYSQL_ROOT_PASSWORD`
- **`.env` 禁止提交**，已被 `backend/.gitignore` 排除

## 常用命令

```powershell
# 激活后端虚拟环境
d:\project\myapp\backend\.venv\Scripts\Activate.ps1

# 登录数据库（密码见 backend/.env）
mysql -u myapp -p myapp

# 启动后端（默认 127.0.0.1:8008，端口来自 backend/.env 的 HOST/PORT 或 config.py 默认值）
python -m app.main
# 或
uvicorn app.main:app --reload --host 127.0.0.1 --port 8008
```

> 注意：本机 8000、8001 被另一个项目（Cable-layingRobot 的 umi dev 服务）占用，后端统一使用 8008。

前端：用 HBuilderX 打开 `frontend/`，运行到微信开发者工具。首次需在 HBuilderX 设置中配置微信开发者工具安装路径，并在微信开发者工具「设置 → 安全设置」开启服务端口。

## 开发约定

- 前端请求统一走封装后的 `uni.request`，baseURL 区分开发与生产环境，统一注入 token、处理 401
- 线上接口必须是 HTTPS 且域名已备案；本地调试可勾选「不校验合法域名」，真机调试需用局域网 IP 或内网穿透
- 后端接口统一 `/api` 前缀，返回结构 `{ code, message, data }`
- 微信登录流程：前端 `uni.login` 取 code → 后端调 `code2session` 换 openid → 返回自定义 token
- AppSecret、数据库密码、token 密钥只放后端 `.env`，绝不写进前端代码
- 数据库表用 SQLAlchemy 模型定义，用 Alembic 做迁移，不手工改表结构
- 页面路由统一在 `pages.json` 注册，静态资源放 `frontend/static/`

## Git

- 远程仓库：`https://github.com/zzzm0510/myapp.git`，主分支 `main`
- 提交前确认 `.env`、`.venv/`、`unpackage/` 未被跟踪
- 本地与远程同步：`git push origin main`

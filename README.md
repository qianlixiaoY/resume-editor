# 简历在线编辑器（Python + Vue）

- **后端**：FastAPI、SQLite、JWT、密码使用 bcrypt
- **前端**：Vue 3、Vite、TypeScript、Pinia、Axios；开发时 Vite 将 `/api` 代理到本机 8000 端口
- **编辑方式**：**文档内直接编辑（WYSIWYG）**，编辑区使用 `contenteditable`；保存时把整份 **HTML** 存到服务端

## 环境要求

- Python 3.10+（可用 `py -3`）
- Node.js 18+ 与 **npm**

## 后端

```bash
cd resume-editor/backend
py -3 -m venv .venv
# Windows
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\uvicorn.exe app.main:app --reload --host 127.0.0.1 --port 8000
```

可选：将 `backend/.env.example` 复制为 `backend/.env`，并设置 `SECRET_KEY`（生产环境务必修改）。数据库文件默认在 `backend/data/app.db`。

## 前端

新终端中：

```bash
cd resume-editor/frontend
npm install
npm run dev
```

浏览器打开 **http://127.0.0.1:5173**。“注册”会创建用户并初始化一份示例简历；之后用同一账号在“登录”中进入。

## API 说明

- `POST /api/auth/register`：注册，返回 `access_token`
- `POST /api/auth/login`：登录
- `GET /api/auth/me`：当前用户（需 `Authorization: Bearer <token>`）
- `GET /api/resume`：当前用户简历 **HTML**
- `PUT /api/resume`：请求体 `{ "html": "..." }` 整份保存

上线部署时，请在后端 `CORS` 中增加你的正式前端域名，或同域由反向代理提供静态文件。

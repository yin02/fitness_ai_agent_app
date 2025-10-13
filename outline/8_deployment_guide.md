# 部署指南 (Deployment Guide)

## 🚨 重要：部署平台选择

你的应用是 **Python FastAPI** 应用，需要服务器运行。**不能**直接部署到静态网站托管平台！

### ❌ 不推荐的平台
- **Vercel** - 主要用于静态网站和Node.js
- **Netlify** - 主要用于静态网站
- **GitHub Pages** - 仅支持静态HTML

### ✅ 推荐的部署平台

---

## 1. Railway.app（最推荐 🌟）

**优点：**
- ✅ 免费额度充足（每月$5免费额度）
- ✅ 支持Python原生
- ✅ 一键部署
- ✅ 自动HTTPS
- ✅ 环境变量管理简单

### 部署步骤：

1. **访问 Railway**
   ```
   https://railway.app/
   ```

2. **连接 GitHub**
   - 注册/登录 Railway
   - 点击 "New Project"
   - 选择 "Deploy from GitHub repo"
   - 授权并选择 `fitness_app` 仓库

3. **配置环境变量**
   - 进入项目设置 → Variables
   - 添加以下环境变量：
     ```
     OPENROUTER_API_KEY=your_key_here
     TAVILY_API_KEY=your_key_here
     RAPIDAPI_KEY=your_key_here
     PORT=8002
     ```

4. **Railway会自动识别 `railway.json` 并部署！**

5. **获取部署URL**
   - Settings → Generate Domain
   - 你的应用会部署在 `your-app.railway.app`

---

## 2. Render.com（稳定可靠）

**优点：**
- ✅ 完全免费计划
- ✅ 支持Python
- ✅ 自动SSL证书
- ✅ 持久化存储支持

### 部署步骤：

1. **访问 Render**
   ```
   https://render.com/
   ```

2. **创建 Web Service**
   - Dashboard → New → Web Service
   - 连接 GitHub 仓库

3. **配置构建设置**
   ```
   Build Command: pip install -r requirements.txt
   Start Command: uvicorn frontend_web.frontend:app --host 0.0.0.0 --port $PORT
   ```

4. **添加环境变量**
   - Environment → Add Environment Variable
   - 添加三个API密钥

5. **部署**
   - Render会自动检测 `render.yaml` 并部署
   - 首次部署约需5-10分钟

---

## 3. Fly.io（高性能）

**优点：**
- ✅ 全球CDN加速
- ✅ 免费额度充足
- ✅ Docker容器部署

### 部署步骤：

1. **安装 Fly CLI**
   ```bash
   # macOS
   brew install flyctl
   
   # Windows
   pwsh -Command "iwr https://fly.io/install.ps1 -useb | iex"
   ```

2. **登录 Fly**
   ```bash
   flyctl auth login
   ```

3. **初始化项目**
   ```bash
   cd fitness_app
   flyctl launch
   ```

4. **设置环境变量**
   ```bash
   flyctl secrets set OPENROUTER_API_KEY=your_key
   flyctl secrets set TAVILY_API_KEY=your_key
   flyctl secrets set RAPIDAPI_KEY=your_key
   ```

5. **部署**
   ```bash
   flyctl deploy
   ```

---

## 4. Google Cloud Run（企业级）

**优点：**
- ✅ 按使用量付费
- ✅ 自动扩缩容
- ✅ 可靠性高

### 部署步骤：

1. **创建 Dockerfile**
   ```dockerfile
   FROM python:3.13-slim
   
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt
   
   COPY . .
   
   CMD ["uvicorn", "frontend_web.frontend:app", "--host", "0.0.0.0", "--port", "8080"]
   ```

2. **安装 gcloud CLI**
   ```bash
   # macOS
   brew install google-cloud-sdk
   ```

3. **构建并推送镜像**
   ```bash
   gcloud builds submit --tag gcr.io/your-project-id/fitness-app
   ```

4. **部署到 Cloud Run**
   ```bash
   gcloud run deploy fitness-app \
     --image gcr.io/your-project-id/fitness-app \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated \
     --set-env-vars OPENROUTER_API_KEY=xxx,TAVILY_API_KEY=xxx,RAPIDAPI_KEY=xxx
   ```

---

## 5. Heroku（传统但稳定）

⚠️ **注意：Heroku已取消免费计划，最低$7/月**

### 部署步骤：

1. **安装 Heroku CLI**
   ```bash
   brew tap heroku/brew && brew install heroku
   ```

2. **登录并创建应用**
   ```bash
   heroku login
   heroku create your-fitness-app
   ```

3. **设置环境变量**
   ```bash
   heroku config:set OPENROUTER_API_KEY=your_key
   heroku config:set TAVILY_API_KEY=your_key
   heroku config:set RAPIDAPI_KEY=your_key
   ```

4. **部署**
   ```bash
   git push heroku main
   ```

---

## 🔧 关于Vercel部署

如果你**必须**使用Vercel，有两种方案：

### 方案A：转换为Serverless函数（复杂）

需要将FastAPI改为Vercel Serverless函数格式：

```python
# api/index.py
from fastapi import FastAPI
from mangum import Mangum

app = FastAPI()
# ... 你的路由

handler = Mangum(app)
```

然后修改 `vercel.json`:
```json
{
  "builds": [
    {
      "src": "api/index.py",
      "use": "@vercel/python"
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "api/index.py"
    }
  ]
}
```

⚠️ **限制：**
- 每个请求10秒超时
- 无状态（不能维持会话记忆）
- 冷启动延迟高

### 方案B：前后端分离（推荐）

1. **后端部署到Railway/Render**
   - 部署FastAPI到支持Python的平台

2. **前端部署到Vercel**
   - 创建纯静态HTML/JS前端
   - 通过API调用后端

---

## 📋 部署前检查清单

- [ ] 确认 `requirements.txt` 包含所有依赖
- [ ] 创建 `.gitignore`，排除 `venv/`, `secrets.env`
- [ ] 不要提交 `secrets.env` 到Git！
- [ ] 在部署平台设置环境变量
- [ ] 测试本地运行：`bash start_frontend.sh`
- [ ] 确认所有API密钥有效

---

## 🐛 常见部署错误

### 错误1：404 Not Found
**原因：** 平台不支持Python或配置错误  
**解决：** 使用Railway/Render等Python友好平台

### 错误2：500 Internal Server Error
**原因：** 缺少环境变量或依赖未安装  
**解决：** 检查环境变量配置，查看部署日志

### 错误3：Import Error
**原因：** 依赖版本不兼容  
**解决：** 锁定依赖版本：`pip freeze > requirements.txt`

### 错误4：Port Binding Error
**原因：** 端口配置错误  
**解决：** 使用 `--port $PORT`，让平台动态分配端口

---

## 🎯 推荐部署流程（初学者）

1. **Railway部署（最简单）**
   - 注册Railway → 连接GitHub → 添加环境变量 → 部署完成
   - 耗时：10分钟

2. **测试部署**
   - 访问生成的URL
   - 测试聊天功能
   - 测试工具调用

3. **监控日志**
   - Railway/Render都提供实时日志
   - 查看错误和性能

---

## 🔒 安全提示

1. **永远不要**将API密钥提交到GitHub
2. 使用环境变量管理所有密钥
3. 定期轮换API密钥
4. 启用HTTPS（部署平台通常自动提供）
5. 考虑添加速率限制

---

## 📞 需要帮助？

如果部署遇到问题，请提供：
1. 使用的部署平台
2. 错误日志截图
3. `requirements.txt` 内容
4. 部署配置文件（`railway.json` 或 `render.yaml`）

---

**最后更新**: 2025-10-13  
**推荐平台**: Railway.app


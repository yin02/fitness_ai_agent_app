# 🚀 快速部署指南 - 解决你的404错误

## ❌ 你遇到的问题

```
404: NOT_FOUND
Code: NOT_FOUND
ID: sfo1::xq2jr-1760384389106-cd888aa6aec9
```

**原因分析：**
- 你的应用是 **Python FastAPI** 应用，需要服务器运行
- Vercel 主要支持静态网站和 Node.js
- 缺少正确的部署配置

---

## ✅ 3分钟快速解决方案

### 方案1：使用 Railway（最推荐）🌟

**为什么选Railway：**
- ✅ 完全免费（每月$5额度）
- ✅ 一键部署
- ✅ 原生支持Python
- ✅ 自动HTTPS

**步骤：**

1. **访问 Railway**
   ```
   https://railway.app/
   ```

2. **连接GitHub仓库**
   - 点击 "New Project"
   - 选择 "Deploy from GitHub repo"
   - 授权并选择你的 `fitness_app` 仓库

3. **添加环境变量**
   - 点击项目 → Variables
   - 添加以下三个变量：
     ```
     OPENROUTER_API_KEY=你的密钥
     TAVILY_API_KEY=你的密钥
     RAPIDAPI_KEY=你的密钥
     ```

4. **等待部署完成**
   - Railway会自动检测 `railway.json`
   - 约2-3分钟后部署完成

5. **获取访问链接**
   - Settings → Generate Domain
   - 访问你的应用：`https://your-app.railway.app`

---

### 方案2：使用 Render.com（稳定）

**步骤：**

1. **访问 Render**
   ```
   https://render.com/
   ```

2. **创建 Web Service**
   - Dashboard → New → Web Service
   - 连接你的GitHub仓库

3. **配置构建命令**
   ```
   Build Command: pip install -r requirements.txt
   Start Command: uvicorn frontend_web.frontend:app --host 0.0.0.0 --port $PORT
   ```

4. **添加环境变量**
   - Environment tab
   - 添加三个API密钥

5. **部署**
   - 点击 "Create Web Service"
   - 首次部署约5-10分钟

---

### 方案3：本地测试（0成本）

如果只是想测试，可以先在本地运行：

```bash
# 1. 激活虚拟环境
cd fitness_app
source venv/bin/activate

# 2. 启动服务器
bash start_frontend.sh

# 3. 访问
# 打开浏览器访问：http://localhost:8002
```

---

## 📋 部署前检查清单

确保完成以下步骤：

- [ ] ✅ 已创建 `requirements.txt`（已有）
- [ ] ✅ 已创建 `railway.json` 或 `render.yaml`（已创建）
- [ ] ✅ 已将代码推送到GitHub
- [ ] ⚠️ **不要**将 `secrets.env` 提交到Git
- [ ] ⚠️ 在部署平台手动添加环境变量

---

## 🔑 环境变量设置

你需要以下三个API密钥：

### 1. OPENROUTER_API_KEY
- 注册：https://openrouter.ai/
- 获取免费API密钥
- 复制密钥

### 2. TAVILY_API_KEY
- 注册：https://tavily.com/
- 免费额度：1000次/月
- 复制密钥

### 3. RAPIDAPI_KEY
- 注册：https://rapidapi.com/
- 订阅 ExerciseDB API（免费计划）
- 复制密钥

---

## 🐛 常见错误排查

### 错误1：部署后依然404
**解决：** 检查日志，确认服务器是否正确启动

### 错误2：500 Internal Server Error
**解决：** 检查环境变量是否正确设置

### 错误3：Import Error
**解决：** 确认 `requirements.txt` 包含所有依赖

---

## 📞 需要帮助？

如果部署还有问题，请提供：
1. 使用的部署平台（Railway/Render/其他）
2. 错误日志截图
3. 是否已添加环境变量

---

## 🎯 推荐部署流程（总结）

**最简单的方法：Railway.app**

1. 注册Railway → 连接GitHub → 添加环境变量 → 完成！
2. 总耗时：**5-10分钟**
3. 完全免费

**立即开始：** https://railway.app/

---

**更新时间**: 2025-10-13  
**适用平台**: Railway, Render, Fly.io, Google Cloud Run, Heroku


# 🚀 Vercel部署完整指南

## 📊 当前部署状态

✅ **Status**: Ready  
🌐 **主域名**: https://fitness-ai-agent-app.vercel.app  
📅 **最后更新**: Just now  
🔧 **配置**: Serverless Functions

---

## ⚠️ 重要：Vercel部署的特殊要求

你的应用是 **Python FastAPI**，但Vercel主要为 **Node.js** 优化。因此需要特殊配置：

### 我已经为你做的配置：

1. ✅ **创建 `api/index.py`** - Serverless函数入口
2. ✅ **更新 `vercel.json`** - 路由和构建配置
3. ✅ **添加 `mangum`** - FastAPI到Serverless适配器
4. ✅ **配置超时时间** - 60秒（AI响应需要时间）

---

## 🔄 立即行动：重新部署

### 步骤1：提交新的配置文件

```bash
cd /Users/sunyin/github/fitness_app

# 添加所有新文件
git add api/ vercel.json requirements.txt

# 提交
git commit -m "Add Vercel serverless configuration with Mangum adapter"

# 推送到GitHub
git push origin main
```

### 步骤2：Vercel自动重新部署

推送后，Vercel会自动：
1. 检测到新的提交
2. 开始构建（约2-3分钟）
3. 部署新版本

**监控部署：**
- 访问 https://vercel.com/dashboard
- 查看你的项目 `fitness-ai-agent-app`
- 点击最新的 Deployment
- 查看 Build Logs 和 Function Logs

---

## 🔑 步骤3：设置环境变量（必须！）

你的应用需要3个API密钥：

### 在Vercel Dashboard设置：

1. **访问项目设置**
   ```
   Dashboard → fitness-ai-agent-app → Settings → Environment Variables
   ```

2. **添加以下变量：**

   | Variable Name | Value | Environments |
   |---------------|-------|--------------|
   | `OPENROUTER_API_KEY` | 你的OpenRouter密钥 | Production, Preview, Development |
   | `TAVILY_API_KEY` | 你的Tavily密钥 | Production, Preview, Development |
   | `RAPIDAPI_KEY` | 你的RapidAPI密钥 | Production, Preview, Development |

3. **保存后重新部署：**
   - Deployments → 最新部署 → 三个点菜单 → "Redeploy"

---

## 🧪 步骤4：测试部署

### 方法1：浏览器访问

打开浏览器访问：
```
https://fitness-ai-agent-app.vercel.app
```

**预期结果：**
- ✅ 显示健身教练聊天界面
- ✅ 可以输入消息
- ✅ AI可以回复

### 方法2：使用测试脚本

```bash
# 在项目目录运行
python test_deployment.py

# 选择选项 1（Vercel URL）
# 查看所有endpoint的测试结果
```

### 方法3：手动测试API

```bash
# 测试主页
curl https://fitness-ai-agent-app.vercel.app

# 测试API
curl https://fitness-ai-agent-app.vercel.app/chat/memory
```

---

## 🐛 常见问题排查

### 问题1：仍然404 Not Found

**可能原因：**
- ❌ 新配置未推送到GitHub
- ❌ Vercel未自动重新部署
- ❌ `api/index.py` 路径错误

**解决步骤：**
```bash
# 1. 确认文件存在
ls api/index.py

# 2. 确认已提交
git status

# 3. 如果有未提交的文件，重新提交
git add .
git commit -m "Fix Vercel deployment"
git push origin main

# 4. 在Vercel手动触发重新部署
```

---

### 问题2：500 Internal Server Error

**可能原因：**
- ❌ 环境变量未设置
- ❌ Python依赖安装失败
- ❌ Import路径错误

**解决步骤：**
1. 检查 Vercel Dashboard → Environment Variables
2. 确保三个API密钥都已添加
3. 查看 Function Logs 找到具体错误
4. 如果是 `ModuleNotFoundError`，检查 `requirements.txt`

**查看日志：**
```
Vercel Dashboard → Deployments → 最新部署 → Function Logs
```

---

### 问题3：Build Failed

**可能原因：**
- ❌ `requirements.txt` 语法错误
- ❌ Python版本不兼容
- ❌ 依赖包版本冲突

**解决步骤：**
```bash
# 1. 本地测试依赖安装
pip install -r requirements.txt

# 2. 如果失败，锁定所有版本
pip freeze > requirements.txt

# 3. 提交修复
git add requirements.txt
git commit -m "Fix dependencies"
git push
```

---

### 问题4：Function Timeout

**症状：** API调用超过10秒后超时

**原因：** Vercel Hobby计划限制10秒，Pro计划60秒

**解决方案：**

**选项A：优化响应速度**
- 减少AI生成的token数量
- 优化工具调用逻辑
- 使用更快的模型

**选项B：升级Vercel Pro**
- 费用：$20/月
- 超时限制：60秒
- 不推荐（成本高）

**选项C：切换到Railway（推荐）**
- 完全免费
- 无超时限制
- 更适合Python后端
- 5分钟完成部署

---

## 📊 Vercel限制总结

| 限制项 | Hobby计划 | Pro计划 | Railway对比 |
|--------|-----------|---------|-------------|
| **函数超时** | 10秒 | 60秒 | 无限制 |
| **内存** | 1GB | 1GB | 8GB |
| **构建时间** | 45分钟 | 45分钟 | 无限制 |
| **部署数** | 100/天 | 6000/天 | 无限制 |
| **费用** | 免费 | $20/月 | $5免费额度/月 |
| **Python支持** | ⚠️ 受限 | ⚠️ 受限 | ✅ 原生 |

---

## 🎯 我的建议

### 如果你的目标是：

#### 1️⃣ **快速演示/测试**
→ **继续使用Vercel**  
- 按上述步骤重新部署
- 设置环境变量
- 测试基本功能

#### 2️⃣ **长期稳定运行**
→ **强烈推荐切换到Railway**  

**为什么Railway更适合：**
- ✅ 不需要Mangum适配
- ✅ 不需要改代码结构
- ✅ 没有10秒超时限制
- ✅ 实时日志更易调试
- ✅ 支持长时间AI对话
- ✅ 部署更简单（5分钟）

**Railway部署步骤：**
```
1. 访问 https://railway.app/
2. New Project → Deploy from GitHub
3. 选择 fitness_app 仓库
4. 添加3个环境变量
5. 完成！
```

---

## 📋 Vercel部署检查清单

在提交支持工单前，确认以下步骤：

- [ ] ✅ `api/index.py` 文件已创建
- [ ] ✅ `vercel.json` 已更新（使用api/index.py）
- [ ] ✅ `requirements.txt` 包含 `mangum>=0.17.0`
- [ ] ✅ 所有文件已提交并推送到GitHub
- [ ] ✅ Vercel已重新部署（查看Deployments）
- [ ] ✅ 环境变量已在Vercel设置（3个API密钥）
- [ ] ✅ 部署状态显示 "Ready"（绿色）
- [ ] ✅ Build Logs 没有红色错误
- [ ] ✅ 访问主域名可以看到页面

---

## 🔧 调试命令速查

```bash
# 1. 检查本地文件
ls -la api/
cat api/index.py
cat vercel.json

# 2. 测试本地运行
source venv/bin/activate
python -m pip install mangum
uvicorn api.index:handler --reload

# 3. 提交更改
git status
git add api/ vercel.json requirements.txt
git commit -m "Add Vercel serverless support"
git push origin main

# 4. 测试部署
python test_deployment.py
```

---

## 📞 还需要帮助？

如果按照上述步骤仍然有问题，请提供：

1. **Vercel Build Logs截图**
   - Dashboard → Deployments → 最新部署 → Building

2. **Vercel Function Logs截图**
   - Dashboard → Deployments → 最新部署 → Functions

3. **环境变量确认**
   - Settings → Environment Variables（不要泄露密钥值）

4. **错误信息**
   - 浏览器访问时的具体错误
   - 浏览器Console的错误（F12 → Console）

---

## 🚀 快速切换到Railway（推荐）

如果Vercel太复杂，5分钟切换到Railway：

```bash
# 不需要任何代码修改！
# 直接使用现有的 railway.json

1. 访问 https://railway.app/
2. 注册/登录
3. New Project → Deploy from GitHub repo
4. 选择 fitness_app
5. Settings → Variables → 添加3个API密钥
6. 等待2分钟
7. Settings → Generate Domain
8. 完成！访问你的新URL
```

**Railway优势：**
- 🚀 2分钟部署完成
- 🔧 不需要Mangum适配
- 📊 实时日志查看
- ⏱️ 无超时限制
- 💰 每月$5免费额度

---

**最后更新**: 2025-10-13  
**适用版本**: Vercel Serverless + Python FastAPI  
**推荐替代方案**: Railway.app


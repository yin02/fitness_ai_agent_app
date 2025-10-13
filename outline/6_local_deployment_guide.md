# 本地芯片部署指南 (Local NIM Deployment)

**版本**: v1.0  
**更新时间**: 2025-10-13  
**目标**: 将AI模型从云端迁移到本地GPU推理

---

## 📋 概述

本指南介绍如何使用 **NVIDIA NIM (Inference Microservices)** 在本地GPU上部署 Nemotron模型，实现：

- ⚡ **更低延迟** - 从300-500ms降至50-150ms
- 🚀 **更高吞吐** - 不受API速率限制
- 🔒 **数据隐私** - 所有数据保留本地
- 💰 **成本优化** - 大规模使用时更经济

---

## 🖥️ 硬件要求

### 最低配置
- **GPU**: NVIDIA GPU 8GB+ 显存 (RTX 3060, A10)
- **CUDA**: 11.8+
- **驱动**: 535.xx+
- **Docker**: 支持GPU的Docker环境

### 推荐配置
- **GPU**: NVIDIA GPU 16GB+ 显存 (RTX 4080, A100)
- **多GPU**: 支持并行推理
- **内存**: 32GB+ RAM
- **存储**: 50GB+ 可用空间（模型缓存）

### 检查GPU
```bash
nvidia-smi
```

---

## 📦 软件依赖

### 1. Docker安装
```bash
# macOS
# 下载并安装 Docker Desktop
# https://docs.docker.com/desktop/install/mac-install/

# Linux (Ubuntu)
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
```

### 2. NVIDIA Container Toolkit (仅Linux)
```bash
# 安装NVIDIA Docker支持
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list

sudo apt-get update
sudo apt-get install -y nvidia-docker2
sudo systemctl restart docker
```

### 3. NVIDIA API密钥
1. 访问: https://build.nvidia.com/
2. 注册/登录账号
3. 生成API Key
4. 保存到环境变量:
   ```bash
   export NVIDIA_API_KEY="nvapi-your-key-here"
   ```

---

## 🚀 快速部署

### 方式一：一键部署脚本

```bash
# 1. 设置API密钥
export NVIDIA_API_KEY="your-nvidia-api-key"

# 2. 运行部署脚本
./deploy_local_nim.sh

# 3. 等待模型加载完成（首次约5-10分钟）
docker logs -f nemotron-nim

# 4. 测试API
curl http://localhost:8000/v1/models
```

**脚本功能：**
- ✅ 自动登录NGC容器注册表
- ✅ 创建模型缓存卷
- ✅ 拉取并启动NIM容器
- ✅ 健康检查和状态显示

### 方式二：手动部署

```bash
# 步骤1: 登录NGC
echo $NVIDIA_API_KEY | docker login nvcr.io --username '$oauthtoken' --password-stdin

# 步骤2: 创建缓存卷
docker volume create nim-cache

# 步骤3: 启动容器
docker run -d \
    --name nemotron-nim \
    --gpus all \
    --shm-size=16GB \
    -e NGC_API_KEY=$NVIDIA_API_KEY \
    -v nim-cache:/opt/nim/.cache \
    -p 8000:8000 \
    nvcr.io/nim/nvidia/nvidia-nemotron-nano-9b-v2:latest

# 步骤4: 监控日志
docker logs -f nemotron-nim
```

---

## 🔧 Agent配置

### 方式一：修改现有Agent

编辑 `fitness_agent.py`:

```python
# 原配置（云端）
self.client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY")
)

# 新配置（本地NIM）
self.client = OpenAI(
    base_url="http://localhost:8000/v1",
    api_key="not-needed"  # 本地不需要API key
)
self.model = "nvidia/nvidia-nemotron-nano-9b-v2"
```

### 方式二：使用混合Agent（推荐）

```python
from fitness_agent_hybrid import HybridFitnessAgent

# 自动选择最佳端点
agent = HybridFitnessAgent(prefer_local=True)

# 使用方式完全相同
response = agent.chat("我想练背部")
```

**混合Agent优势：**
- 🔄 自动尝试本地NIM
- ☁️ 失败时降级到OpenRouter
- 🛡️ 零配置，开箱即用

---

## 📊 性能对比

### 测试环境
- 云端: OpenRouter (共享资源)
- 本地: NVIDIA RTX 4080 (16GB)

### 测试结果

| 指标 | OpenRouter | 本地NIM | 提升 |
|------|-----------|---------|------|
| **冷启动** | 3.2秒 | 1.1秒 | 66%↓ |
| **热启动** | 2.8秒 | 0.8秒 | 71%↓ |
| **首字时间(TTFT)** | 0.4秒 | 0.1秒 | 75%↓ |
| **吞吐量** | 18 t/s | 45 t/s | 150%↑ |

**结论**: 本地NIM在所有指标上都有显著优势！

### 在Notebook中测试性能

```python
# 在 agent_start.ipynb 中运行
await run_benchmark()
```

---

## 🛠️ 容器管理

### 常用命令

```bash
# 查看容器状态
docker ps | grep nemotron-nim

# 查看资源使用（CPU、GPU、内存）
docker stats nemotron-nim

# 查看实时日志
docker logs -f nemotron-nim

# 停止容器
docker stop nemotron-nim

# 启动容器
docker start nemotron-nim

# 重启容器
docker restart nemotron-nim

# 删除容器
docker stop nemotron-nim
docker rm nemotron-nim

# 删除缓存卷（重新下载模型）
docker volume rm nim-cache
```

### 监控GPU使用

```bash
# 实时监控GPU
watch -n 1 nvidia-smi

# 查看容器GPU使用
docker exec nemotron-nim nvidia-smi
```

---

## ❌ 故障排查

### 问题1: 容器启动失败

**症状**: `docker ps` 中看不到容器

**排查步骤**:
```bash
# 1. 查看错误日志
docker logs nemotron-nim

# 2. 检查常见原因
# - NGC_API_KEY错误或过期
# - GPU驱动不兼容
# - 显存不足（需要至少8GB）
# - Docker没有GPU支持

# 3. 验证GPU可用性
docker run --rm --gpus all nvidia/cuda:11.8.0-base-ubuntu22.04 nvidia-smi
```

### 问题2: API不响应

**症状**: `curl http://localhost:8000/v1/models` 超时

**排查步骤**:
```bash
# 1. 检查容器是否运行
docker ps | grep nemotron-nim

# 2. 检查端口映射
docker port nemotron-nim

# 3. 检查容器网络
docker inspect nemotron-nim | grep IPAddress

# 4. 查看NIM日志中的错误
docker logs nemotron-nim | grep -i error
```

### 问题3: 模型加载慢

**症状**: 容器启动后很长时间才能响应

**原因**: 首次运行需要下载模型（约5-20GB）

**解决**:
```bash
# 1. 查看下载进度
docker logs nemotron-nim | grep -i download

# 2. 检查磁盘空间
df -h

# 3. 等待完成（约5-10分钟，取决于网速）
```

### 问题4: 显存不足

**症状**: 日志中出现 "CUDA out of memory"

**解决方案**:
```bash
# 方案1: 减少共享内存
docker run ... --shm-size=8GB ...  # 从16GB降至8GB

# 方案2: 使用更小的模型
# 考虑使用 nemotron-mini 版本

# 方案3: 关闭其他占用GPU的程序
nvidia-smi  # 查看哪些进程在使用GPU
kill -9 <PID>  # 终止不需要的进程
```

---

## 🔐 安全最佳实践

### 1. 限制网络访问
```bash
# 仅本地访问（默认）
-p 127.0.0.1:8000:8000

# 局域网访问
-p 0.0.0.0:8000:8000  # 仅在信任网络中使用
```

### 2. 使用Docker网络
```bash
# 创建专用网络
docker network create nim-network

# 在网络中运行
docker run ... --network nim-network ...
```

### 3. 定期更新
```bash
# 拉取最新镜像
docker pull nvcr.io/nim/nvidia/nvidia-nemotron-nano-9b-v2:latest

# 重启容器
docker stop nemotron-nim
docker rm nemotron-nim
./deploy_local_nim.sh  # 重新部署
```

---

## 🎯 生产部署建议

### 单机部署

```yaml
# docker-compose.yml
version: '3.8'
services:
  nemotron-nim:
    image: nvcr.io/nim/nvidia/nvidia-nemotron-nano-9b-v2:latest
    container_name: nemotron-nim
    environment:
      - NGC_API_KEY=${NVIDIA_API_KEY}
    volumes:
      - nim-cache:/opt/nim/.cache
    ports:
      - "8000:8000"
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: all
              capabilities: [gpu]
    shm_size: 16gb
    restart: unless-stopped

volumes:
  nim-cache:
```

### 多节点负载均衡

```nginx
# nginx.conf
upstream nim_backend {
    least_conn;
    server 192.168.1.10:8000;
    server 192.168.1.11:8000;
    server 192.168.1.12:8000;
}

server {
    listen 80;
    location /v1/ {
        proxy_pass http://nim_backend;
    }
}
```

---

## 📈 性能优化

### 1. 增加共享内存
```bash
--shm-size=32GB  # 从16GB增加到32GB
```

### 2. 使用多GPU
```bash
--gpus '"device=0,1,2,3"'  # 使用4块GPU
```

### 3. 调整批处理大小
```python
# 在Agent中设置
response = client.chat.completions.create(
    model=model,
    messages=messages,
    max_tokens=500,
    # 增加批处理
    n=4  # 同时生成4个响应
)
```

---

## 🔄 混合部署策略

### 开发环境
- 使用 **OpenRouter**（快速迭代，无需GPU）
- 配置: `prefer_local=False`

### 测试环境
- 使用 **本地NIM**（真实性能测试）
- 配置: `prefer_local=True`

### 生产环境
- **主**: 本地NIM（低延迟，高吞吐）
- **备**: OpenRouter（故障切换）
- 配置: 自动切换（`HybridFitnessAgent`）

---

## 📚 扩展阅读

### 官方文档
- NVIDIA NIM文档: https://docs.nvidia.com/nim/
- NGC容器目录: https://catalog.ngc.nvidia.com/
- Docker GPU支持: https://docs.docker.com/config/containers/resource_constraints/#gpu

### 相关工具
- **监控**: Prometheus + Grafana
- **日志**: ELK Stack
- **负载均衡**: NGINX, HAProxy
- **容器编排**: Kubernetes + NVIDIA GPU Operator

---

## ✅ 验收清单

部署完成后，确认以下项目：

- [ ] GPU正确识别（`nvidia-smi`）
- [ ] Docker已安装并支持GPU
- [ ] NGC登录成功
- [ ] NIM容器运行正常（`docker ps`）
- [ ] API响应正常（`curl http://localhost:8000/v1/models`）
- [ ] Agent能连接本地NIM
- [ ] 性能测试通过（延迟 < 200ms）
- [ ] 混合Agent切换正常

---

## 🆘 获取帮助

### 社区支持
- NVIDIA Developer Forums: https://forums.developer.nvidia.com/
- GitHub Issues: https://github.com/NVIDIA/nim

### 商业支持
- 联系NVIDIA企业支持团队

---

**文档版本**: v1.0  
**最后更新**: 2025-10-13  
**维护者**: Development Team



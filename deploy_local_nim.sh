#!/bin/bash

echo "=================================================="
echo "🚀 部署本地 NVIDIA NIM (Nemotron)"
echo "=================================================="

# 检查Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker未安装，请先安装Docker"
    echo "   macOS: https://docs.docker.com/desktop/install/mac-install/"
    echo "   Linux: https://docs.docker.com/engine/install/"
    exit 1
fi

# 检查NVIDIA_API_KEY
if [ -z "$NVIDIA_API_KEY" ]; then
    echo "❌ 未设置 NVIDIA_API_KEY 环境变量"
    echo "   请运行: export NVIDIA_API_KEY=your-key-here"
    exit 1
fi

echo "✅ Docker已安装"
echo "✅ NVIDIA_API_KEY已设置"

# 步骤1: 登录NGC
echo ""
echo "📝 步骤1: 登录NGC容器注册表..."
echo $NVIDIA_API_KEY | docker login nvcr.io --username '$oauthtoken' --password-stdin

if [ $? -ne 0 ]; then
    echo "❌ NGC登录失败"
    exit 1
fi
echo "✅ NGC登录成功"

# 步骤2: 创建缓存卷
echo ""
echo "📝 步骤2: 创建模型缓存卷..."
if docker volume inspect nim-cache &> /dev/null; then
    echo "⚠️  nim-cache卷已存在，跳过创建"
else
    docker volume create nim-cache
    echo "✅ nim-cache卷创建成功"
fi

# 步骤3: 停止并删除旧容器（如果存在）
echo ""
echo "📝 步骤3: 清理旧容器..."
if docker ps -a | grep -q nemotron-nim; then
    docker stop nemotron-nim 2>/dev/null
    docker rm nemotron-nim 2>/dev/null
    echo "✅ 旧容器已清理"
else
    echo "⚠️  未发现旧容器"
fi

# 步骤4: 启动NIM容器
echo ""
echo "📝 步骤4: 启动NIM容器..."
echo "   这可能需要几分钟下载模型文件（首次运行）..."

docker run -d \
    --name nemotron-nim \
    --gpus all \
    --shm-size=16GB \
    -e NGC_API_KEY=$NVIDIA_API_KEY \
    -v nim-cache:/opt/nim/.cache \
    -p 8000:8000 \
    nvcr.io/nim/nvidia/nvidia-nemotron-nano-9b-v2:latest

if [ $? -eq 0 ]; then
    echo "✅ NIM容器启动成功！"
    echo ""
    echo "📊 容器状态："
    docker ps | grep nemotron-nim
    echo ""
    echo "🔗 API端点: http://localhost:8000/v1"
    echo "📝 查看日志: docker logs -f nemotron-nim"
    echo "🛑 停止容器: docker stop nemotron-nim"
    echo ""
    echo "⏳ 等待模型加载完成（约1-2分钟）..."
    echo "   运行以下命令测试: curl http://localhost:8000/v1/models"
else
    echo "❌ NIM容器启动失败"
    exit 1
fi

echo ""
echo "=================================================="
echo "✅ 部署完成！"
echo "=================================================="



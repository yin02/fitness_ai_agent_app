#!/bin/bash

# Vercel部署一键脚本
# 用于修复Vercel 404错误并重新部署

set -e

echo "🚀 Fitness AI Coach - Vercel部署脚本"
echo "======================================"
echo ""

# 检查是否在正确的目录
if [ ! -f "requirements.txt" ]; then
    echo "❌ 错误：请在项目根目录运行此脚本"
    exit 1
fi

# 检查git状态
echo "📋 检查Git状态..."
if ! git diff-index --quiet HEAD --; then
    echo "✅ 发现未提交的更改"
else
    echo "ℹ️ 没有未提交的更改"
fi

# 检查关键文件
echo ""
echo "🔍 检查关键文件..."
files_to_check=(
    "api/index.py"
    "api/__init__.py"
    "vercel.json"
    "requirements.txt"
    "frontend_web/frontend.py"
    "backend/fitness_agent.py"
)

all_files_exist=true
for file in "${files_to_check[@]}"; do
    if [ -f "$file" ]; then
        echo "  ✅ $file"
    else
        echo "  ❌ 缺少: $file"
        all_files_exist=false
    fi
done

if [ "$all_files_exist" = false ]; then
    echo ""
    echo "❌ 缺少必要文件，请检查项目结构"
    exit 1
fi

# 检查mangum依赖
echo ""
echo "🔍 检查依赖..."
if grep -q "mangum" requirements.txt; then
    echo "  ✅ mangum 已在 requirements.txt"
else
    echo "  ❌ mangum 未在 requirements.txt"
    echo "  📝 正在添加..."
    echo "mangum>=0.17.0  # For Vercel serverless deployment" >> requirements.txt
    echo "  ✅ 已添加 mangum"
fi

# 显示vercel.json配置
echo ""
echo "📄 Vercel配置 (vercel.json):"
echo "---"
cat vercel.json | head -n 20
echo "---"

# 询问是否继续
echo ""
read -p "📤 是否提交更改并推送到GitHub？[y/N] " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "❌ 取消部署"
    exit 0
fi

# 提交更改
echo ""
echo "📝 提交更改到Git..."
git add api/ vercel.json requirements.txt outline/ *.md test_deployment.py 2>/dev/null || true

# 检查是否有更改需要提交
if git diff-index --quiet HEAD --; then
    echo "ℹ️  没有需要提交的更改"
else
    git commit -m "Fix Vercel deployment: Add serverless configuration with Mangum"
    echo "✅ 更改已提交"
fi

# 推送到GitHub
echo ""
echo "🚀 推送到GitHub..."
if git push origin main; then
    echo "✅ 推送成功！"
else
    echo "❌ 推送失败，请检查Git配置和网络连接"
    exit 1
fi

# 完成
echo ""
echo "🎉 部署配置已推送到GitHub！"
echo ""
echo "📋 接下来的步骤："
echo "1. 访问 https://vercel.com/dashboard"
echo "2. 查看你的项目 'fitness-ai-agent-app'"
echo "3. 等待自动重新部署（约2-3分钟）"
echo "4. 部署完成后，访问："
echo "   https://fitness-ai-agent-app.vercel.app"
echo ""
echo "⚠️  重要：记得在Vercel设置环境变量！"
echo "Settings → Environment Variables → 添加："
echo "  - OPENROUTER_API_KEY"
echo "  - TAVILY_API_KEY"
echo "  - RAPIDAPI_KEY"
echo ""
echo "🧪 测试部署："
echo "python test_deployment.py"
echo ""
echo "📚 详细文档："
echo "cat VERCEL_DEPLOY.md"
echo ""


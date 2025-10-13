#!/bin/bash

echo "🔍 检查Vercel部署状态..."
echo "================================"
echo ""

URL="https://fitness-ai-agent-app.vercel.app"

echo "测试 1: 主页访问"
STATUS=$(curl -s -o /dev/null -w "%{http_code}" $URL)
echo "  状态码: $STATUS"

if [ "$STATUS" = "200" ]; then
    echo "  ✅ 成功！"
else
    echo "  ❌ 失败（$STATUS）"
fi

echo ""
echo "测试 2: API端点"
API_STATUS=$(curl -s -o /dev/null -w "%{http_code}" $URL/chat/memory)
echo "  状态码: $API_STATUS"

if [ "$API_STATUS" = "200" ]; then
    echo "  ✅ API可用！"
else
    echo "  ❌ API不可用（$API_STATUS）"
fi

echo ""
echo "================================"
echo "访问: $URL"


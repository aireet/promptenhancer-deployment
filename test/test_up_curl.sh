#!/bin/bash

# 快速测试 up.jpg 的 curl 请求脚本

API_URL="http://localhost:8080/gemma3-image"
IMAGE_PATH="/home/echo/gemma3-deployment/test/up.jpg"

echo "🧪 Testing Gemma3 Image API with up.jpg"
echo "======================================"

# 检查图片文件是否存在
if [ ! -f "$IMAGE_PATH" ]; then
    echo "❌ Error: Image file not found at $IMAGE_PATH"
    exit 1
fi

echo "📷 Image: $IMAGE_PATH"
echo "🌐 API: $API_URL"
echo ""

# 测试1: 不带prompt (使用默认)
echo "🚀 Test 1: Default prompt"
echo "-------------------------"
curl -X POST "$API_URL" \
  -H "Content-Type: application/json" \
  -d "{\"image_path\": \"$IMAGE_PATH\"}" \
  -w "\n⏱️  Response time: %{time_total}s\n📊 HTTP Status: %{http_code}\n"

echo ""
echo "======================================"
echo ""

# 测试2: 带自定义prompt
echo "🚀 Test 2: Custom prompt"
echo "------------------------"
curl -X POST "$API_URL" \
  -H "Content-Type: application/json" \
  -d "{
    \"image_path\": \"$IMAGE_PATH\",
    \"prompt\": \"What do you see in this image? Describe it in 20 words.\"
  }" \
  -w "\n⏱️  Response time: %{time_total}s\n📊 HTTP Status: %{http_code}\n"

echo ""
echo "======================================"
echo ""

# 测试3: 中文prompt
echo "🚀 Test 3: Chinese prompt"
echo "-------------------------"
curl -X POST "$API_URL" \
  -H "Content-Type: application/json" \
  -d "{
    \"image_path\": \"$IMAGE_PATH\",
    \"prompt\": \"用中文详细描述这张图片\"
  }" \
  -w "\n⏱️  Response time: %{time_total}s\n📊 HTTP Status: %{http_code}\n"

echo ""
echo "✅ All tests completed!"

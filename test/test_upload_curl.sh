#!/bin/bash

# 测试文件上传接口的 curl 请求脚本

API_URL="http://localhost:8080/gemma3-file"
IMAGE_PATH="/home/echo/gemma3-deployment/test/up.jpg"

echo "📤 Testing Gemma3 File Upload API"
echo "===================================="

# 检查图片文件是否存在
if [ ! -f "$IMAGE_PATH" ]; then
    echo "❌ Error: Image file not found at $IMAGE_PATH"
    exit 1
fi

echo "📷 Image: $IMAGE_PATH"
echo "🌐 API: $API_URL"
echo ""

# 测试文件上传接口
echo "🚀 Testing file upload with multipart/form-data"
echo "-----------------------------------------------"
curl -X POST "$API_URL" \
  -F "file=@$IMAGE_PATH" \
  -F "prompt=Please describe this uploaded image in detail, including colors, objects, and any text you can see." \
  -w "\n⏱️  Response time: %{time_total}s\n📊 HTTP Status: %{http_code}\n" \
  -v

echo ""
echo "✅ File upload test completed!"

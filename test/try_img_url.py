import requests
import time

API_URL = "http://localhost:8080/gemma3-image"
IMAGE_URL = "https://foruda.gitee.com/images/1723632588174107785/48c72068_5259912.png"

# 构建JSON数据
json_payload = {
    "image_path": IMAGE_URL,
    "prompt": "You are a creative director for an AI video generator. This image is the first frame of a video. Your task is to write a concise, actionable prompt that describes the main subject's subsequent motion and camera movement. The prompt must follow the structure:[Motion],[Slight Camera work]",
}

# 记录开始时间
start_time = time.perf_counter()

# 使用requests发送POST请求
response = requests.post(API_URL, json=json_payload)

# 记录结束时间
end_time = time.perf_counter()

# 计算耗时
elapsed_time = end_time - start_time

# 打印响应内容和耗时
if response.ok:
    print("Response:", response.json())
else:
    print("Failed to get response:", response.status_code)

print(f"Request took {elapsed_time:.6f} seconds")
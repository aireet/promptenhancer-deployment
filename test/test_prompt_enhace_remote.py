import requests
import json

# 接口地址
url = "http://promptenhance.ai:8080/hunyuan-prompthenace"

# 请求体
payload = {
    "text": "a cat"
}

# 请求头
headers = {
    "Content-Type": "application/json"
}

def test_api():
    try:
        response = requests.post(url, headers=headers, data=json.dumps(payload))
        response.raise_for_status()  # 如果返回码不是 200，抛出异常

        # 打印原始响应
        print("Status Code:", response.status_code)
        print("Raw Response:", response.text)

        # 尝试解析 JSON
        data = response.json()
        print("\nParsed JSON:")
        print(json.dumps(data, indent=4, ensure_ascii=False))

        # 如果有 description 字段，就单独输出
        if "description" in data:
            print("\nDescription:\n", data["description"])

    except requests.exceptions.RequestException as e:
        print("Request failed:", e)

if __name__ == "__main__":
    test_api()

import requests
import time
import os

API_URL = "http://localhost:8080/gemma3-image"

def test_with_local_image():
    """使用本地图片测试接口"""
    LOCAL_IMAGE_PATH = "/home/echo/gemma3-deployment/test/up.jpg"
    
    # 检查文件是否存在
    if not os.path.exists(LOCAL_IMAGE_PATH):
        print(f"Error: Local image file not found at {LOCAL_IMAGE_PATH}")
        return False
    
    # 构建JSON数据
    json_payload = {
        "image_path": LOCAL_IMAGE_PATH,
        "prompt": "Please describe this image in detail, including any objects, colors, and background elements you can see.",
    }
    
    print(f"Testing with local image: {LOCAL_IMAGE_PATH}")
    return send_request(json_payload)

def test_with_url_image():
    """使用URL图片测试接口"""
    IMAGE_URL = "https://foruda.gitee.com/images/1723632588174107785/48c72068_5259912.png"
    
    json_payload = {
        "image_path": IMAGE_URL,
        "prompt": "Analyze this image and tell me what you see in 30 words or less.",
    }
    
    print(f"Testing with URL image: {IMAGE_URL}")
    return send_request(json_payload)

def test_with_custom_prompt():
    """使用自定义prompt测试"""
    LOCAL_IMAGE_PATH = "/home/echo/gemma3-deployment/test/up.jpg"
    
    if not os.path.exists(LOCAL_IMAGE_PATH):
        print(f"Error: Local image file not found at {LOCAL_IMAGE_PATH}")
        return False
    
    custom_prompt = input("Enter your custom prompt: ")
    
    json_payload = {
        "image_path": LOCAL_IMAGE_PATH,
        "prompt": custom_prompt,
    }
    
    print(f"Testing with custom prompt: '{custom_prompt}'")
    return send_request(json_payload)

def test_without_prompt():
    """测试不提供prompt（使用默认prompt）"""
    LOCAL_IMAGE_PATH = "/home/echo/gemma3-deployment/test/up.jpg"
    
    if not os.path.exists(LOCAL_IMAGE_PATH):
        print(f"Error: Local image file not found at {LOCAL_IMAGE_PATH}")
        return False
    
    json_payload = {
        "image_path": LOCAL_IMAGE_PATH,
        # 不提供prompt，使用默认值
    }
    
    print("Testing without prompt (using default)")
    return send_request(json_payload)

def send_request(json_payload):
    """发送请求并处理响应"""
    print(f"API URL: {API_URL}")
    print(f"Payload: {json_payload}")
    print("-" * 60)
    
    # 记录开始时间
    start_time = time.perf_counter()
    
    try:
        response = requests.post(API_URL, json=json_payload)
        
        # 记录结束时间
        end_time = time.perf_counter()
        elapsed_time = end_time - start_time
        
        if response.ok:
            result = response.json()
            print("✅ Success!")
            print(f"Response: {result}")
            print("-" * 60)
            description = result.get('description', 'No description found')
            print(f"Description: {description}")
            print(f"⏱️  Request took {elapsed_time:.6f} seconds")
            return True
        else:
            print("❌ Failed to get response:")
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.text}")
            print(f"⏱️  Request took {elapsed_time:.6f} seconds")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to the API server.")
        print("Please make sure the server is running on localhost:8080")
        return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Request error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def main():
    """主函数 - 提供测试选项菜单"""
    print("🧪 Gemma3 Image API Test Script")
    print("=" * 60)
    
    while True:
        print("\nSelect test option:")
        print("1. Test with local image")
        print("2. Test with URL image")
        print("3. Test with custom prompt")
        print("4. Test without prompt (default)")
        print("5. Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == "1":
            test_with_local_image()
        elif choice == "2":
            test_with_url_image()
        elif choice == "3":
            test_with_custom_prompt()
        elif choice == "4":
            test_without_prompt()
        elif choice == "5":
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please enter 1-5.")
        
        print("\n" + "=" * 60)

if __name__ == "__main__":
    main()

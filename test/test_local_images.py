import requests
import time
import os
import glob

API_URL = "http://localhost:8080/gemma3-image"

def find_image_files():
    """查找测试目录中的图片文件"""
    test_dir = "/home/echo/gemma3-deployment/test"
    image_extensions = ['*.jpg', '*.jpeg', '*.png', '*.gif', '*.bmp', '*.webp']
    
    image_files = []
    for ext in image_extensions:
        image_files.extend(glob.glob(os.path.join(test_dir, ext)))
        image_files.extend(glob.glob(os.path.join(test_dir, ext.upper())))
    
    return image_files

def test_image_file(image_path, prompt=None):
    """测试单个图片文件"""
    print(f"\n📷 Testing image: {os.path.basename(image_path)}")
    print(f"   Full path: {image_path}")
    
    # 构建请求数据
    json_payload = {"image_path": image_path}
    if prompt:
        json_payload["prompt"] = prompt
        print(f"   Prompt: {prompt}")
    else:
        print("   Using default prompt")
    
    # 记录开始时间
    start_time = time.perf_counter()
    
    try:
        response = requests.post(API_URL, json=json_payload, timeout=60)
        end_time = time.perf_counter()
        elapsed_time = end_time - start_time
        
        if response.ok:
            result = response.json()
            description = result.get('description', 'No description found')
            print(f"   ✅ Success! ({elapsed_time:.2f}s)")
            print(f"   📝 Description: {description[:100]}{'...' if len(description) > 100 else ''}")
            return True
        else:
            print(f"   ❌ Failed: {response.status_code}")
            print(f"   📄 Response: {response.text[:100]}...")
            return False
            
    except requests.exceptions.Timeout:
        print("   ⏰ Request timed out")
        return False
    except requests.exceptions.ConnectionError:
        print("   🔌 Connection error - is the server running?")
        return False
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def main():
    print("🧪 Gemma3 Local Image Test")
    print("=" * 50)
    
    # 查找图片文件
    image_files = find_image_files()
    
    if not image_files:
        print("❌ No image files found in test directory!")
        print("Please add some image files (.jpg, .png, etc.) to the test directory:")
        print("/home/echo/gemma3-deployment/test/")
        return
    
    print(f"📁 Found {len(image_files)} image file(s):")
    for i, img in enumerate(image_files, 1):
        print(f"   {i}. {os.path.basename(img)}")
    
    print(f"\n🌐 API URL: {API_URL}")
    
    # 测试选项
    print("\nTest options:")
    print("1. Test all images with default prompt")
    print("2. Test all images with custom prompt")
    print("3. Test specific image")
    print("4. Quick test (first image only)")
    
    choice = input("\nEnter your choice (1-4): ").strip()
    
    if choice == "1":
        print("\n🚀 Testing all images with default prompt...")
        success_count = 0
        for img_path in image_files:
            if test_image_file(img_path):
                success_count += 1
        print(f"\n📊 Results: {success_count}/{len(image_files)} tests passed")
        
    elif choice == "2":
        custom_prompt = input("Enter custom prompt: ").strip()
        if not custom_prompt:
            custom_prompt = "Describe this image briefly"
        print(f"\n🚀 Testing all images with prompt: '{custom_prompt}'")
        success_count = 0
        for img_path in image_files:
            if test_image_file(img_path, custom_prompt):
                success_count += 1
        print(f"\n📊 Results: {success_count}/{len(image_files)} tests passed")
        
    elif choice == "3":
        print(f"\nSelect image to test (1-{len(image_files)}):")
        try:
            img_index = int(input("Enter number: ")) - 1
            if 0 <= img_index < len(image_files):
                use_custom = input("Use custom prompt? (y/n): ").lower() == 'y'
                prompt = input("Enter prompt: ").strip() if use_custom else None
                test_image_file(image_files[img_index], prompt)
            else:
                print("❌ Invalid image number")
        except ValueError:
            print("❌ Please enter a valid number")
            
    elif choice == "4":
        print("\n🚀 Quick test with first image...")
        test_image_file(image_files[0], "What do you see in this image?")
        
    else:
        print("❌ Invalid choice")

if __name__ == "__main__":
    main()

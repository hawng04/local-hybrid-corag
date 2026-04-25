import os
import google.generativeai as genai
from dotenv import load_dotenv

# Nạp API Key
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=API_KEY)

print("🔍 Đang truy vấn danh sách Model khả dụng cho API Key của bạn...")
print("-" * 50)

try:
    # Liệt kê tất cả các model hỗ trợ tạo text
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(m.name)
    print("-" * 50)
    print("✅ Xong! Hãy chọn một tên model (ví dụ: models/gemini-2.0-flash) copy vào code.")
except Exception as e:
    print(f"❌ Lỗi truy vấn: {e}")
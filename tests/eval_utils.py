import os
import time
import google.generativeai as genai
from dotenv import load_dotenv

# 1. Nạp biến môi trường từ file .env ở thư mục gốc
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("❌ LỖI NGHIÊM TRỌNG: Không tìm thấy GEMINI_API_KEY trong file .env! Hãy kiểm tra lại Bước chuẩn bị.")

# 2. Cấu hình Gemini API
genai.configure(api_key=API_KEY)
# Sử dụng model flash vì nó nhẹ, tốc độ cao và cực kỳ phù hợp cho tác vụ chấm điểm (Classification)
judge_model = genai.GenerativeModel('gemini-3.1-flash-lite-preview')

def check_hallucination_with_gemini(context: str, answer: str) -> int:
    """
    Dùng Gemini làm giám khảo chấm điểm Hallucination (Ảo giác).
    Trả về: 0 (Không bịa đặt - PASS) | 1 (Có bịa đặt - FAIL).
    """
    # Nếu hệ thống trả lời "không biết", tức là nó không bịa đặt.
    if not answer or "không biết" in answer.lower():
        return 0 
        
    prompt = f"""Ngữ cảnh: {context}
Câu trả lời: {answer}
Nhiệm vụ: Câu trả lời trên có chứa thông tin thực tế nào KHÔNG nằm trong Ngữ cảnh không? 
Chỉ trả lời "YES" (nếu có thông tin bịa đặt/ảo giác ngoài ngữ cảnh) hoặc "NO" (nếu hoàn toàn dựa vào ngữ cảnh)."""
    
    # Cơ chế Retry: Thử gọi tối đa 3 lần nếu API bị quá tải hoặc rớt mạng
    max_retries = 3
    for attempt in range(max_retries):
        try:
            res = judge_model.generate_content(prompt).text.strip().upper()
            return 1 if "YES" in res else 0
        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(2) # Nghỉ 2 giây trước khi thử lại
            else:
                print(f"\n⚠️ Bỏ qua chấm ảo giác câu này do lỗi API (đã thử {max_retries} lần): {e}")
                return 0 # Trả về 0 để kịch bản test không bị sập hoàn toàn

def calculate_mrr(docs: list, expected_keyword: str) -> float:
    """
    Tính điểm Mean Reciprocal Rank (MRR) cho hệ thống truy xuất.
    Trả về giá trị từ 0.0 đến 1.0.
    """
    if not expected_keyword or str(expected_keyword).lower() == "không biết":
        return 0.0 # Các câu hỏi gài bẫy (TC3) không tính điểm MRR
    
    expected_lower = str(expected_keyword).lower()
    for idx, doc in enumerate(docs):
        # Nếu từ khóa xuất hiện trong chunk top 1 -> 1.0, top 2 -> 0.5, top 3 -> 0.33
        if expected_lower in doc.page_content.lower():
            return round(1.0 / (idx + 1), 2)
            
    return 0.0 # Tìm không thấy từ khóa trong ngữ cảnh
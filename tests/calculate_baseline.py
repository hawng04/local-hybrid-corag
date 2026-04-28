import pandas as pd
import glob
import os
import warnings

warnings.filterwarnings('ignore')

def calculate_metrics_from_old_files():
    # 1. Tìm các file csv cũ của Baseline RAG 
    # (Đảm bảo đường dẫn/tên file khớp với file bạn đang lưu)
    csv_files = glob.glob("tests/baseline_raw_TC-*.csv") 
    
    if not csv_files:
        print("❌ Không tìm thấy file CSV cũ nào của Baseline RAG. Hãy kiểm tra lại thư mục.")
        return

    print(f"🔍 Đã tìm thấy {len(csv_files)} file CSV cũ của Baseline RAG.\n")

    total_mrr = 0
    total_time = 0
    total_hallucination = 0
    total_questions = 0

    for file in csv_files:
        try:
            df = pd.read_csv(file)
            
            # Bỏ qua các file không có đủ cột cần thiết
            required_cols = ['MRR', 'Thời gian phản hồi (s)', 'Hallucination Flag']
            if not all(col in df.columns for col in required_cols):
                print(f"⚠️ File {file} thiếu cột dữ liệu, bỏ qua.")
                continue

            num_q = len(df)
            if num_q == 0: continue

            # Cộng dồn các chỉ số
            total_mrr += df['MRR'].sum()
            total_time += df['Thời gian phản hồi (s)'].sum()
            total_hallucination += df['Hallucination Flag'].sum()
            total_questions += num_q

        except Exception as e:
            print(f"Lỗi đọc file {file}: {e}")

    if total_questions == 0:
        print("Không có dữ liệu hợp lệ để tính toán.")
        return

    # 2. Tính trung bình cộng cho tất cả Test Case
    avg_mrr = total_mrr / total_questions
    avg_time = total_time / total_questions
    # Tỷ lệ ảo giác = (Số câu có ảo giác / Tổng số câu) * 100
    hallucination_rate = (total_hallucination / total_questions) * 100 

    # 3. In kết quả để điền vào Bảng IV
    print("="*60)
    print("KẾT QUẢ ĐỂ ĐIỀN VÀO HÀNG 1 - BẢNG IV (BASELINE RAG)")
    print("="*60)
    print(f"Kiến trúc hệ thống: 1. RAG Căn bản (Chỉ dùng FAISS)")
    print(f"MRR (Điểm hạng):     {round(avg_mrr, 2)}")
    print(f"Thời gian TB (s):    {round(avg_time, 1)}")
    print(f"Tỷ lệ Ảo giác (%):   {round(hallucination_rate, 1)}%")
    print("="*60)

if __name__ == "__main__":
    calculate_metrics_from_old_files()
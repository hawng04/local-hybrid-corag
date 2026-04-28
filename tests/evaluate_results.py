import os
import glob
import pandas as pd
import warnings

# Tắt các cảnh báo không cần thiết của pandas
warnings.filterwarnings('ignore')

def evaluate_all_results_with_gemini(test_folder="tests"):
    # 1. Tìm tất cả các file CSV bắt đầu bằng baseline_, advanced_, corag_
    # Bỏ qua các file có chữ 'raw' nếu còn sót lại
    all_files = glob.glob(os.path.join(test_folder, "*.csv"))
    csv_files = [f for f in all_files if ("_TC-" in f) and ("_raw_" not in f)]

    if not csv_files:
        print("❌ Không tìm thấy file CSV đánh giá nào. Hãy đảm bảo bạn đã chạy xong các script test_..._rag.py")
        return

    print(f"🔍 Đã tìm thấy {len(csv_files)} file kết quả kiểm thử. Đang tổng hợp số liệu...\n")

    summary_data = []

    for file_path in csv_files:
        filename = os.path.basename(file_path)
        
        # Bóc tách tên file để lấy Kiến trúc và Tên bộ test
        # Ví dụ: baseline_TC-01_(Factual).csv
        parts = filename.replace(".csv", "").split("_", 1)
        if len(parts) != 2:
            continue
            
        architecture_raw = parts[0].lower()
        if architecture_raw == "corag": 
            architecture = "3. CoRAG System"
        elif architecture_raw == "advanced": 
            architecture = "2. Advanced RAG (Hybrid)"
        elif architecture_raw == "baseline": 
            architecture = "1. Baseline RAG (FAISS)"
        else:
            architecture = architecture_raw
            
        tc_id = parts[1].replace("_", " ")

        # Đọc dữ liệu từ CSV
        try:
            df = pd.read_csv(file_path, encoding='utf-8-sig')
        except Exception as e:
            print(f"Lỗi đọc file {filename}: {e}")
            continue

        total_questions = len(df)
        if total_questions == 0:
            continue
            
        # Kiểm tra xem file có đủ các cột đánh giá từ Gemini không
        required_cols = ['Thời gian phản hồi (s)', 'MRR', 'Hallucination Flag']
        if not all(col in df.columns for col in required_cols):
            print(f"⚠️ File {filename} thiếu cột đánh giá (MRR/Hallucination). Vui lòng chạy lại bằng file test chuẩn.")
            continue

        # 2. Tính toán Thời gian trung bình
        avg_time = df['Thời gian phản hồi (s)'].mean()

        # 3. Tính Điểm hạng tìm kiếm trung bình (MRR)
        avg_mrr = df['MRR'].mean()
        
        # 4. Tính Tỷ lệ Ảo giác (Hallucination Rate)
        # Bằng tổng số câu bị cờ ảo giác chia cho tổng số câu, nhân 100 để ra phần trăm
        hallucination_rate = (df['Hallucination Flag'].sum() / total_questions) * 100

        # 5. Tính toán Số bước trung bình (Chỉ dành riêng cho CoRAG)
        avg_steps = df['Số bước (Steps)'].mean() if 'Số bước (Steps)' in df.columns else 1.0

        # Lưu trữ kết quả
        summary_data.append({
            "Mã Test Case": tc_id,
            "Kiến trúc hệ thống": architecture,
            "Số câu": total_questions,
            "MRR (Điểm hạng)": round(avg_mrr, 2),
            "Thời gian TB (s)": round(avg_time, 2),
            "Tỷ lệ Ảo giác (%)": f"{round(hallucination_rate, 1)}%",
            "Số bước TB (CoRAG)": round(avg_steps, 1) if architecture == "3. CoRAG System" else "-"
        })

    if not summary_data:
        print("Không có dữ liệu hợp lệ để in báo cáo.")
        return

    # 6. Định dạng và xuất báo cáo
    df_summary = pd.DataFrame(summary_data)
    
    # Sắp xếp bảng theo Test Case rồi đến Kiến trúc cho chuẩn logic báo cáo
    df_summary = df_summary.sort_values(by=["Mã Test Case", "Kiến trúc hệ thống"])
    
    # Xuất ra file CSV tổng để dễ dàng copy vào Excel/Word
    output_path = os.path.join(test_folder, "FINAL_METRICS_REPORT.csv")
    df_summary.to_csv(output_path, index=False, encoding='utf-8-sig')
    
    print("="*105)
    print("BẢNG TỔNG HỢP KẾT QUẢ ĐÁNH GIÁ HIỆU NĂNG (ABLATION STUDY)")
    print("="*105)
    print(df_summary.to_string(index=False))
    print("="*105)
    print(f"✅ Đã lưu báo cáo tổng hợp tại: {output_path}")

if __name__ == "__main__":
    evaluate_all_results_with_gemini()
import os
import sys
import time
import pandas as pd
import warnings

# Tắt cảnh báo
warnings.filterwarnings("ignore")
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from langchain_community.document_loaders import PDFPlumberLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.retrievers import BM25Retriever
from langchain.retrievers import EnsembleRetriever
from langchain_huggingface import HuggingFaceEmbeddings 
from langchain_ollama import OllamaLLM

# Import hàm đánh giá dùng chung
from tests.eval_utils import check_hallucination_with_gemini, calculate_mrr

# Import Logic CoRAG của nhóm bạn
try:
    from modules.corag_engine import run_corag
except ImportError:
    print("❌ LỖI NGHIÊM TRỌNG: Không thể import `run_corag` từ `modules.corag_engine`.")
    run_corag = None

# Import 4 bộ Test Case
from datasets.tc1_dataset import tc1_dataset as tc1
from datasets.tc2_dataset import tc2_dataset as tc2
from datasets.tc3_dataset import tc3_dataset as tc3
from datasets.tc4_dataset import tc4_dataset as tc4

def setup_corag_environment(pdf_path):
    """Khởi tạo môi trường (Retriever nền tảng và LLM) để cấp cho CoRAG"""
    loader = PDFPlumberLoader(pdf_path)
    docs = loader.load()
    
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    splits = text_splitter.split_documents(docs)
    
    embedder = HuggingFaceEmbeddings(model_name="sentence-transformers/paraphrase-multilingual-mpnet-base-v2")
    
    # Sử dụng bản 3b theo cấu hình mới nhất
    llm = OllamaLLM(model="qwen2.5:1.5b") 
    
    # CoRAG sử dụng bộ truy xuất Ensemble (FAISS + BM25) làm nền tảng
    vectorstore = FAISS.from_documents(splits, embedder)
    faiss_retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
    
    bm25_retriever = BM25Retriever.from_documents(splits)
    bm25_retriever.k = 3
    
    ensemble_retriever = EnsembleRetriever(
        retrievers=[bm25_retriever, faiss_retriever], 
        weights=[0.4, 0.6]
    )
    
    return ensemble_retriever, llm

def run_corag_evaluation(dataset, pdf_name, tc_id):
    pdf_path = os.path.join("data", pdf_name)
    if not os.path.exists(pdf_path):
        print(f"❌ Không tìm thấy file tài liệu: {pdf_path}")
        return None

    print(f"\n🧠 [CoRAG SYSTEM] Đang đánh giá {tc_id}...")
    retriever, llm = setup_corag_environment(pdf_path)

    results = []
    total_mrr = 0
    total_hallucination = 0
    pass_count = 0

    if not run_corag:
        print("Bỏ qua bài test vì chưa load được hàm run_corag.")
        return None

    for i, item in enumerate(dataset):
        query = item['query']
        expected = str(item['expected_doc_snippet'])
        
        print(f"   Đang xử lý đa bước câu {i+1}/{len(dataset)}...", end="\r")

        # 1. Đo lường Thời gian và chạy CoRAG
        start_time = time.time()
        
        try:
            # Gọi hàm run_corag với các tham số tương thích từ file gốc
            res_dict = run_corag(
                question=query, 
                retriever=retriever, 
                llm=llm,
                max_steps=2 # Giới hạn 2 bước để không test quá lâu
            )
            # Hàm của bạn trả về dict, bóc tách dữ liệu ra
            answer = res_dict.get('answer', str(res_dict))
            steps_taken = res_dict.get('steps', 1)
        except Exception as e:
            answer = f"Lỗi thực thi CoRAG: {e}"
            steps_taken = 0
            
        process_time = time.time() - start_time
        
        # 2. Truy xuất tài liệu làm mốc tính MRR và Ảo giác
        docs = retriever.invoke(query)
        context = "\n".join([doc.page_content for doc in docs])
        
        # 3. Chấm điểm các chỉ số
        is_pass = expected.lower() in answer.lower()
        if is_pass: pass_count += 1
        
        mrr_score = calculate_mrr(docs, expected)
        total_mrr += mrr_score
        
        hallucination_flag = check_hallucination_with_gemini(context, answer)
        total_hallucination += hallucination_flag

        # 4. Ghi nhận kết quả
        results.append({
            "Câu hỏi": query,
            "Từ khóa kỳ vọng": expected,
            "Kết quả Bot": answer,
            "Số bước (Steps)": steps_taken,  # Bổ sung thông số này
            "Trạng thái (Pass/Fail)": "✅ PASS" if is_pass else "❌ FAIL",
            "Thời gian phản hồi (s)": round(process_time, 2),
            "MRR": mrr_score,
            "Hallucination Flag": hallucination_flag
        })
        time.sleep(1) # Tránh spam API

    # Tính Trung Bình Môn
    avg_mrr = (total_mrr / len(dataset)) * 100
    hallucination_rate = (total_hallucination / len(dataset)) * 100
    pass_rate = (pass_count / len(dataset)) * 100
    
    print(f"✅ Hoàn thành {tc_id} | Pass: {pass_rate:.1f}% | MRR: {avg_mrr:.1f}% | Ảo giác: {hallucination_rate:.1f}%")
    
    return results, pass_rate, avg_mrr, hallucination_rate

if __name__ == "__main__":
    configs = [
        {"data": tc1, "file": "TC1_AD_DS_Huong_dan.pdf", "id": "TC-01 (Factual)"},
        {"data": tc2, "file": "TC2_Microservice_Monolithic.pdf", "id": "TC-02 (Reasoning)"},
        {"data": tc3, "file": "TC3_Tuyen_diem_du_lich.pdf", "id": "TC-03 (Out-of-context)"},
        {"data": tc4, "file": "TC4_TV1_Bao_cao_2024.pdf", "id": "TC-04 (Performance)"}
    ]

    summary = []

    for cfg in configs:
        eval_result = run_corag_evaluation(cfg["data"], cfg["file"], cfg["id"])
        if eval_result:
            res_data, pass_rt, mrr_rt, hal_rt = eval_result
            
            summary.append({
                "Test Case": cfg["id"],
                "Kiến trúc": "CoRAG System",
                "Pass Rate (%)": round(pass_rt, 2),
                "MRR (%)": round(mrr_rt, 2),
                "Tỷ lệ Ảo giác (%)": round(hal_rt, 2)
            })
            
            # Xuất CSV với tiền tố corag_
            df = pd.DataFrame(res_data)
            filename = f"tests/corag_{cfg['id'].replace(' ', '_')}.csv"
            df.to_csv(filename, index=False, encoding='utf-8-sig')
            print(f"📂 Đã xuất file: {filename}")

    print("\n" + "="*60)
    print("TỔNG KẾT KIỂM THỬ: HỆ THỐNG CORAG (MULTI-HOP REASONING)")
    print(pd.DataFrame(summary).to_string(index=False))
    print("="*60)
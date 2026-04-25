import os
import sys
import time
import pandas as pd
import warnings

# Tắt cảnh báo để Terminal sạch sẽ
warnings.filterwarnings("ignore")

# Thêm thư mục gốc vào path để import các modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
# from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_ollama import OllamaLLM
from langchain_community.retrievers import BM25Retriever
from langchain.retrievers import EnsembleRetriever
from langchain_community.document_loaders import PDFPlumberLoader

# Import logic thật từ dự án của bạn
from modules.corag_engine import run_corag

# Import các bộ dữ liệu test (đảm bảo tên biến khớp với file bạn đã lưu)
from datasets.tc1_dataset import tc1_dataset as tc1
from datasets.tc2_dataset import tc2_dataset as tc2
from datasets.tc3_dataset import tc3_dataset as tc3
from datasets.tc4_dataset import tc4_dataset as tc4

# --- ĐỒNG BỘ LOGIC TỪ APP.PY VÀ LOADER.PY ---
def setup_real_engine(pdf_path):
    """Khởi tạo Engine giống hệt như lúc chạy Web thật"""
    # 1. Load (Dùng logic PDFPlumber như trong loader.py)
    loader = PDFPlumberLoader(pdf_path)
    docs = loader.load()
    
    # 2. Chunking (Giống app.py)
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    splits = text_splitter.split_documents(docs)
    
    # 3. Embeddings & LLM (Giống app.py)
    embedder = HuggingFaceEmbeddings(
        model_name="sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
    )
    llm = OllamaLLM(model="qwen2.5:1.5b") # Bạn có thể đổi lại 7b nếu RAM đủ
    
    # 4. Ensemble Retriever (Vũ khí bí mật của bạn)
    faiss_vdb = FAISS.from_documents(splits, embedder)
    faiss_retriever = faiss_vdb.as_retriever(search_kwargs={"k": 3})
    bm25_retriever = BM25Retriever.from_documents(splits)
    bm25_retriever.k = 3
    
    ensemble_retriever = EnsembleRetriever(
        retrievers=[bm25_retriever, faiss_retriever], 
        weights=[0.4, 0.6]
    )
    
    return ensemble_retriever, llm

def get_standard_rag_response(retriever, llm, query):
    """Logic Standard RAG (giống app.py)"""
    context_docs = retriever.invoke(query)
    context_text = "\n\n".join([doc.page_content for doc in context_docs])
    
    # Prompt chuẩn từ app.py (Hỗ trợ cả Việt/Anh)
    prompt = f"""Sử dụng ngữ cảnh sau đây để trả lời câu hỏi. 
Nếu bạn không biết, chỉ cần nói là bạn "không biết". 
Trả lời ngắn gọn (3-4 câu).

Ngữ cảnh: {context_text}
Câu hỏi: {query}
Trả lời:"""
    
    return llm.invoke(prompt)

# --- TRÌNH CHẠY KIỂM THỬ SO SÁNH ---
def run_comparison_test(dataset, pdf_name, tc_id):
    pdf_path = os.path.join("data", pdf_name)
    if not os.path.exists(pdf_path):
        print(f"❌ Thiếu file: {pdf_path}")
        return None

    print(f"\n🔥 Đang đánh giá chuyên sâu {tc_id}...")
    start_init = time.time()
    retriever, llm = setup_real_engine(pdf_path)
    print(f"✅ Hệ thống sẵn sàng (Khởi tạo: {time.time() - start_init:.2f}s)")

    full_results = []
    rag_hits = 0
    corag_hits = 0

    for i, item in enumerate(dataset):
        query = item['query']
        expected = str(item['expected_doc_snippet']).lower()
        
        # 1. Test Standard RAG
        t0 = time.time()
        ans_rag = get_standard_rag_response(retriever, llm, query)
        dur_rag = time.time() - t0
        pass_rag = expected in ans_rag.lower()
        if pass_rag: rag_hits += 1

        # 2. Test CoRAG (Dùng hàm thật từ corag_engine.py)
        t1 = time.time()
        # Lưu ý: run_corag trả về (answer, tokens) hoặc kết quả tùy cấu trúc bạn viết
        # Ở đây mình xử lý để lấy phần text trả về
        ans_corag_raw = run_corag(query, retriever, llm)
        ans_corag = ans_corag_raw[0] if isinstance(ans_corag_raw, tuple) else str(ans_corag_raw)
        dur_corag = time.time() - t1
        pass_corag = expected in ans_corag.lower()
        if pass_corag: corag_hits += 1

        print(f" [{i+1}/{len(dataset)}] RAG: {'OK' if pass_rag else '..'} | CoRAG: {'OK' if pass_corag else '..'}", end="\r")

        full_results.append({
            "Câu hỏi": query,
            "Từ khóa": expected,
            "RAG_Status": "✅" if pass_rag else "❌",
            "CoRAG_Status": "✅" if pass_corag else "❌",
            "Time_RAG": round(dur_rag, 2),
            "Time_CoRAG": round(dur_corag, 2),
            "Answer_RAG": ans_rag,
            "Answer_CoRAG": ans_corag
        })

    # Tính toán Accuracy
    acc_rag = (rag_hits / len(dataset)) * 100
    acc_corag = (corag_hits / len(dataset)) * 100
    
    return full_results, acc_rag, acc_corag

if __name__ == "__main__":
    configs = [
        {"data": tc1, "file": "TC1_AD_DS_Huong_dan.pdf", "id": "TC-01 (Factual)"},
        {"data": tc2, "file": "TC2_Microservice_Monolithic.pdf", "id": "TC-02 (Reasoning)"},
        {"data": tc3, "file": "TC3_Tuyen_diem_du_lich.pdf", "id": "TC-03 (Out-of-context)"},
        {"data": tc4, "file": "TC4_TV1_Bao_cao_2024.pdf", "id": "TC-04 (Performance)"}
    ]

    summary_table = []

    for cfg in configs:
        res, acc_r, acc_c = run_comparison_test(cfg["data"], cfg["file"], cfg["id"])
        summary_table.append({
            "Mã Test": cfg["id"],
            "RAG Accuracy (%)": round(acc_r, 2),
            "CoRAG Accuracy (%)": round(acc_c, 2)
        })
        
        # Xuất CSV so sánh song song
        df = pd.DataFrame(res)
        df.to_csv(f"tests/comparison_{cfg['id'].replace(' ', '_')}.csv", index=False, encoding='utf-8-sig')

    print("\n" + "="*60)
    print("BẢNG SO SÁNH HIỆU NĂNG CHI TIẾT (SMARTDOC AI)")
    print(pd.DataFrame(summary_table))
    print("="*60)
    print("Mẹo: Mở các file .csv trong thư mục tests để xem chi tiết từng câu trả lời.")
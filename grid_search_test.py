import time
import numpy as np
from langchain_community.document_loaders import PDFPlumberLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.retrievers import BM25Retriever
from langchain_classic.retrievers import EnsembleRetriever

# 1. TẬP DỮ LIỆU KIỂM THỬ (10 câu lấy từ file project_report_final.pdf)
test_dataset = [
    {
        "query": "Mô hình ngôn ngữ Qwen2.5 hỗ trợ context dài tối đa bao nhiêu tokens?", 
        "expected_doc_snippet": "128k tokens"
    },
    {
        "query": "Theo cấu trúc kiến trúc tổng quan (Data Layer), thành phần nào dùng để lưu trữ vector?", 
        "expected_doc_snippet": "faiss vector store"
    },
    {
        "query": "Trong cấu hình chia nhỏ văn bản (Text Splitter), tham số overlap giữa các đoạn là bao nhiêu?", 
        "expected_doc_snippet": "chunk_overlap=100"
    },
    {
        "query": "Phiên bản của framework Streamlit được sử dụng để làm Frontend là phiên bản nào?", 
        "expected_doc_snippet": "streamlit 1.41.1"
    },
    {
        "query": "Trong phần cấu hình LLM (LLM Configuration), tham số repeat_penalty được đặt là bao nhiêu?", 
        "expected_doc_snippet": "repeat_penalty = 1.1"
    },
    {
        "query": "Câu hỏi được sử dụng trong Test Case số 3 (Câu hỏi ngoài ngữ cảnh) là gì?", 
        "expected_doc_snippet": "how to solve differential equations"
    },
    {
        "query": "Theo bảng so sánh hiệu năng, thời gian sinh Embedding cho 100 chunks mất khoảng bao lâu?", 
        "expected_doc_snippet": "5-10 giây"
    },
    {
        "query": "Lệnh nào được dùng để kích hoạt môi trường ảo (virtual environment) trên hệ điều hành Windows?", 
        "expected_doc_snippet": "venv\\scripts\\activate"
    },
    {
        "query": "Ưu điểm đầu tiên về tính riêng tư (Privacy) của hệ thống là gì?", 
        "expected_doc_snippet": "không gửi data ra ngoài"
    },
    {
        "query": "Trong yêu cầu phát triển Câu hỏi 7 (Thêm hybrid search), sinh viên cần phải so sánh hiệu năng với phương pháp nào?", 
        "expected_doc_snippet": "pure vector search"
    }
]

print("⏳ Khởi tạo Model Embedding (Có thể mất chút thời gian)...")
embedder = HuggingFaceEmbeddings(model_name="sentence-transformers/paraphrase-multilingual-mpnet-base-v2")

# CHÚ Ý: Đổi tên file PDF của em cho khớp với dòng này
file_path = "data/project_report_final.pdf" 
print(f"📄 Đang đọc và băm tài liệu: {file_path} ...")

try:
    docs = PDFPlumberLoader(file_path).load()
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    all_chunks = splitter.split_documents(docs)
    print(f"✅ Đã tạo {len(all_chunks)} chunks.")
except Exception as e:
    print(f"❌ Lỗi đọc file PDF. Đảm bảo file {file_path} nằm cùng thư mục. Lỗi: {e}")
    exit()

print("🔍 Khởi tạo các Vector Database...")
faiss_v = FAISS.from_documents(all_chunks, embedder)
faiss_retriever = faiss_v.as_retriever(search_kwargs={"k": 3})

bm25_retriever = BM25Retriever.from_documents(all_chunks)
bm25_retriever.k = 3

hybrid_r = EnsembleRetriever(
    retrievers=[bm25_retriever, faiss_retriever], 
    weights=[0.5, 0.5] # Khởi tạo tạm
)

# Thử nghiệm các cấu hình trọng số khác nhau [BM25, FAISS]
weight_configs = [
    [0.2, 0.8],
    [0.3, 0.7],
    [0.4, 0.6],
    [0.5, 0.5],
    [0.6, 0.4]  # Thêm một mốc thiên về BM25 để xem thử
]

print("\n🚀 BẮT ĐẦU CHẠY GRID SEARCH...")
print("-" * 50)

for w_bm25, w_faiss in weight_configs:
    hybrid_r.weights = [w_bm25, w_faiss]
    mrr_scores = []
    
    for item in test_dataset:
        query = item["query"]
        expected_text = item["expected_doc_snippet"].lower()
        
        # Gọi truy xuất
        retrieved_docs = hybrid_r.invoke(query)
        
        rank = 0
        for i, doc in enumerate(retrieved_docs):
            # Clean text loại bỏ dấu cách thừa để khớp dễ hơn
            content_cleaned = " ".join(doc.page_content.lower().split())
            expected_cleaned = " ".join(expected_text.split())
            
            if expected_cleaned in content_cleaned:
                rank = i + 1 
                break
                
        if rank > 0:
            mrr_scores.append(1.0 / rank)
        else:
            mrr_scores.append(0.0) 
            
    mean_mrr = np.mean(mrr_scores)
    print(f"Cấu hình BM25: {w_bm25:.1f} | FAISS: {w_faiss:.1f} ---> Điểm MRR: {mean_mrr:.3f}")

print("-" * 50)
print("🎯 HOÀN TẤT! Hãy xem cấu hình nào có điểm MRR cao nhất.")
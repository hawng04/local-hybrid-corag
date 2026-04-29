import streamlit as st
import gc
import time
import os
from concurrent.futures import ThreadPoolExecutor
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
# from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_ollama import OllamaLLM
from langchain_community.retrievers import BM25Retriever
from langchain_classic.retrievers import EnsembleRetriever
# from langchain.retrievers import EnsembleRetriever
# from langchain.retrievers.ensemble import EnsembleRetriever
# from langchain_community.retrievers import EnsembleRetriever
from modules.loader import load_and_clean_document
from modules.corag_engine import run_corag
import threading
from streamlit.runtime.scriptrunner import add_script_run_ctx, get_script_run_ctx

# --- TẦNG HIỂN THỊ ---
st.set_page_config(page_title="SmartDoc AI", layout="wide")
st.title("🤖 SmartDoc AI - Intelligent Document Q&A")

def clear_memory():
    gc.collect()

if "sessions" not in st.session_state:
    st.session_state.sessions = {}
if "active_id" not in st.session_state:
    st.session_state.active_id = None
if "session_to_delete" not in st.session_state:
    st.session_state.session_to_delete = None
if "uploader_key_counter" not in st.session_state:
    st.session_state.uploader_key_counter = 0

@st.cache_resource
def init_models():
    embedder = HuggingFaceEmbeddings(
        model_name="sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
    )
    llm = OllamaLLM(model="qwen2.5:1.5b-instruct-q4_K_M", temperature=0.7)
    return embedder, llm
# --- CÁC HÀM DIALOG XÁC NHẬN (CÂU HỎI 3) ---
@st.dialog("⚠️ Xác nhận xóa lịch sử")
def confirm_clear_history():
    st.write("Bạn có chắc chắn muốn xóa TOÀN BỘ lịch sử các phiên chat không?")
    c1, c2 = st.columns(2)
    if c1.button("Xóa toàn bộ", use_container_width=True, type="primary"):
        st.session_state.sessions = {}
        st.session_state.active_id = None
        st.rerun()
    if c2.button("Hủy bỏ", use_container_width=True):
        st.rerun()

@st.dialog("⚠️ Xác nhận xóa Vector Store")
def confirm_clear_vector_store():
    st.write("Bạn có chắc chắn muốn xóa tất cả tài liệu đã tải lên không? Thao tác này sẽ làm rỗng hệ thống RAG hiện tại.")
    c1, c2 = st.columns(2)
    if c1.button("Xóa tài liệu", use_container_width=True, type="primary"):
        # Xóa tất cả các session đang chứa retriever/vector store
        st.session_state.sessions = {}
        st.session_state.active_id = None

        st.session_state.uploader_key_counter += 1
        # Dọn rác bộ nhớ
        gc.collect() 
        st.rerun()
    if c2.button("Hủy bỏ", use_container_width=True):
        st.rerun()

# --- NẾU MUỐN THÊM XÁC NHẬN CHO TỪNG PHIÊN (Nút 🗑️) ---
@st.dialog("⚠️ Xác nhận xóa phiên chat")
def confirm_delete_session():
    # Lấy ID từ session state
    s_id = st.session_state.session_to_delete 
    if not s_id: 
        return
        
    st.write(f"Bạn có muốn xóa phiên chat **{s_id[:15]}...** không?")
    c1, c2 = st.columns(2)
    if c1.button("Xóa phiên này", use_container_width=True, type="primary"):
        if s_id in st.session_state.sessions:
            del st.session_state.sessions[s_id]
        if st.session_state.active_id == s_id:
            st.session_state.active_id = None
            
        # [QUAN TRỌNG] Đặt lại biến trạng thái và Rerun
        st.session_state.session_to_delete = None 
        st.rerun()
        
    if c2.button("Hủy bỏ", use_container_width=True):
        st.session_state.session_to_delete = None
        st.rerun()

embedder, llm = init_models()

# --- SIDEBAR: CẤU HÌNH ---
with st.sidebar:
    st.header("⚙️ Cấu hình hệ thống")
    # Đưa slider lên đầu để các hàm bên dưới có thể dùng biến ngay
    chunk_size = st.slider("Chunk Size", 500, 2000, 1000, step=100)
    chunk_overlap = st.slider("Chunk Overlap", 50, 500, 100, step=50)
    
    chat_mode = st.selectbox(
        "Phương pháp tìm kiếm:",
        ["RAG Truyền thống", "CoRAG (Đa bước)", "So sánh cả hai"],
        index=0
    )
    
    max_steps = st.slider("Số vòng suy luận CoRAG", 2, 5, 3) if "CoRAG" in chat_mode or "So sánh" in chat_mode else 3

    st.divider()
    st.header("📁 Tải tài liệu")
    current_uploader_key = f"uploader_{st.session_state.uploader_key_counter}"
    
    uploaded_files = st.file_uploader(
        "Chọn PDF/DOCX", 
        type=["pdf", "docx"], 
        accept_multiple_files=True, 
        key=current_uploader_key # Dùng key mới này
    )

    if uploaded_files:
        if st.button("Xử lý tài liệu", use_container_width=True):
            with st.spinner("Đang xử lý..."):
                start_load = time.time()
                all_chunks = []
                for file in uploaded_files:
                    data = load_and_clean_document(file)
                    if data:
                        splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
                        file_chunks = splitter.split_documents(data)
                        for chunk in file_chunks:
                            chunk.metadata["source_file"] = file.name
                        all_chunks.extend(file_chunks)
                
                if all_chunks:
                    start_embed = time.time()
                    faiss_v = FAISS.from_documents(all_chunks, embedder)
                    faiss_retriever = faiss_v.as_retriever(search_kwargs={"k": 3})
                    bm25_retriever = BM25Retriever.from_documents(all_chunks)
                    bm25_retriever.k = 3
                    
                    hybrid_r = EnsembleRetriever(
                        retrievers=[bm25_retriever, faiss_retriever], weights=[0.4, 0.6]
                    )
                    
                    session_id = ", ".join([f.name for f in uploaded_files])[:30]
                    file_names = [f.name for f in uploaded_files]
                    st.session_state.sessions[session_id] = {
                        "messages": [],
                        "retriever": hybrid_r, 
                        "faiss_retriever": faiss_retriever, # [THÊM MỚI] Lưu riêng FAISS để nhúng filter
                        "file_names": file_names,           # [THÊM MỚI] Lưu danh sách tên file
                        "metrics": {"load_time": time.time()-start_load, "embed_time": time.time()-start_embed}
                    }
                    st.session_state.active_id = session_id
                    st.rerun()

    st.divider()
    st.header("📜 Lịch sử phiên")
    
    # [THÊM MỚI] Hai nút xóa theo đúng yêu cầu Câu hỏi 3
    col_btn1, col_btn2 = st.columns(2)
    if col_btn1.button("Clear History", use_container_width=True):
        confirm_clear_history()
    if col_btn2.button("Clear Vector Store", use_container_width=True):
        confirm_clear_vector_store()
        
    st.markdown("---") # Đường kẻ phân cách nhẹ

    # Khối code cũ hiển thị từng session
    for s_id in list(st.session_state.sessions.keys()):
        col1, col2 = st.columns([0.8, 0.2])
        if col1.button(f"📄 {s_id[:15]}", key=f"sel_{s_id}", use_container_width=True):
            st.session_state.active_id = s_id
            st.rerun()
            
        # Cập nhật nút thùng rác: Thay vì xóa thẳng thì gọi Dialog
        if col2.button("🗑️", key=f"del_btn_{s_id}"):
            st.session_state.session_to_delete = s_id


    if st.session_state.session_to_delete:
        confirm_delete_session()

# --- KHU VỰC CHAT ---
if st.session_state.active_id:
    current_session = st.session_state.sessions[st.session_state.active_id]
    st.info(f"Đang chat với: **{st.session_state.active_id}**")

    available_files = current_session.get("file_names", [])
    if len(available_files) > 1: # Chỉ hiện bộ lọc nếu tải từ 2 file trở lên
        selected_files = st.multiselect(
            "🎯 Lọc phạm vi tìm kiếm (Metadata Filter):",
            options=available_files,
            default=available_files # Mặc định là tìm trong tất cả các file
        )
        
        # Áp dụng filter động vào FAISS retriever
        # Hàm lambda này sẽ loại bỏ các chunk có 'source_file' không nằm trong danh sách selected_files
        if "faiss_retriever" in current_session:
            current_session["faiss_retriever"].search_kwargs["filter"] = lambda metadata: metadata.get("source_file") in selected_files

    for message in current_session["messages"]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if "metrics_str" in message: st.caption(message["metrics_str"])

    if user_input := st.chat_input("Hỏi gì đó..."):
        with st.chat_message("user"):
            st.markdown(user_input)
        current_session["messages"].append({"role": "user", "content": user_input})

        with st.chat_message("assistant"):
            # 1. Tạo chat history
            chat_history = ""
            for msg in current_session["messages"][-5:-1]:
                prefix = "Human: " if msg["role"] == "user" else "AI: "
                chat_history += f"{prefix}{msg['content']}\n"

            if "retriever" not in current_session and "vector_store" in current_session:
                 current_session["retriever"] = current_session["vector_store"].as_retriever()

            retriever = current_session.get("retriever")
            if not retriever:
                st.error("Không tìm thấy dữ liệu tìm kiếm cho phiên này!")
                st.stop()

            # 2. Chia cột hiển thị
            if chat_mode == "So sánh cả hai":
                col_rag, col_corag = st.columns(2)
                rag_box, corag_box = col_rag.container(), col_corag.container()
            elif chat_mode == "RAG Truyền thống":
                rag_box, corag_box = st.container(), None
            else:
                rag_box, corag_box = None, st.container()

            # --- ĐỊNH NGHĨA 2 TASKS (Đã sửa lỗi NoSessionContext & Lấy Full Data) ---
            def task_rag():
                add_script_run_ctx(threading.current_thread(), current_ctx)
                s = time.time()
                with rag_box:
                    with st.spinner("⚡ RAG đang tra cứu nhanh..."):
                        docs = retriever.invoke(user_input)
                        ctx = "\n".join([d.page_content for d in docs])
                        p = f"LỊCH SỬ:\n{chat_history}\nNGỮ CẢNH:\n{ctx}\nCÂU HỎI: {user_input}\nTrình bày câu trả lời ngắn gọn, chính xác, có cấu trúc.\nTRẢ LỜI:"
                        res = llm.invoke(p)
                return res, time.time() - s, docs

            current_ctx = get_script_run_ctx()
            def task_corag():
                add_script_run_ctx(threading.current_thread(), current_ctx)
                s = time.time()
                
                # Sử dụng st.spinner để hiển thị trạng thái loading trực quan
                with corag_box: 
                    with st.spinner("🧠 CoRAG đang phân tích và truy xuất đa bước..."):
                        # Chỉ gọi hàm run_corag MỘT LẦN duy nhất ở đây
                        corag_data = run_corag(question=f"{chat_history}\n{user_input}", retriever=retriever, llm=llm, max_steps=max_steps)
                
                # Trả về kết quả luôn
                return corag_data.get("answer", ""), time.time() - s, corag_data 

            # --- KÍCH HOẠT CHẠY SONG SONG THỰC SỰ ---
            rag_res, corag_res, r_time, c_time, r_docs = "", "", 0.0, 0.0, []
            corag_full_data = {}
            

            with ThreadPoolExecutor(max_workers=2) as executor:
                f_rag = executor.submit(task_rag) if rag_box else None
                f_corag = executor.submit(task_corag) if corag_box else None

                # Thu hoạch kết quả RAG trước
                if f_rag:
                    rag_res, r_time, r_docs = f_rag.result()
                    with rag_box:
                        if chat_mode == "So sánh cả hai": st.subheader("⚡ RAG")
                        st.markdown(rag_res)
                        st.caption(f"⏱️ {r_time:.2f}s")
                        if r_docs:
                            with st.expander("🔍 Nguồn trích dẫn chi tiết"):
                                for i, d in enumerate(r_docs[:2]):
                                    file_name = d.metadata.get('source_file', 'N/A')
                                    page_val = d.metadata.get('page', 'N/A')
                                    page_display = f"Trang {page_val + 1}" if isinstance(page_val, int) else "N/A"
                                    
                                    st.markdown(f"**[{i+1}] 📄 {file_name} | 📌 {page_display}**")
                                    
                                    # Tách phần xử lý chuỗi ra khỏi f-string để tránh lỗi dấu gạch chéo ngược (\n)
                                    clean_content = d.page_content.replace('\n', ' ')[:300]
                                    st.info(f"_{clean_content}..._")

                # Thu hoạch kết quả CoRAG với spinner an toàn ở luồng chính
                if f_corag:
                    with corag_box:
                        if chat_mode == "So sánh cả hai": st.subheader("🧠 CoRAG")
                        corag_res, c_time, corag_full_data = f_corag.result()
                        st.markdown(corag_res)
                        st.caption(f"⏱️ {c_time:.2f}s")

            # --- VẼ BẢNG THỐNG KÊ SO SÁNH ---
            if chat_mode == "So sánh cả hai" and f_rag and f_corag:
                st.divider()
                st.markdown("### 📊 So sánh nhanh hiệu năng")
                
                # Bóc tách dữ liệu
                rag_words = len(rag_res.split())
                corag_words = len(corag_res.split())
                rag_docs_count = len(r_docs)
                corag_steps = len(corag_full_data.get("chain", []))
                corag_docs_count = corag_full_data.get("total_docs", 0)
                rag_has_num = "Có" if any(char.isdigit() for char in rag_res) else "Không"
                corag_has_num = "Có" if any(char.isdigit() for char in corag_res) else "Không"

                # Hiển thị bảng 3 cột
                c1, c2, c3 = st.columns(3)
                with c1:
                    st.markdown(f"**Số bước (RAG / CoRAG)**\n### 1 / {corag_steps}")
                    st.markdown(f"**Độ dài từ (RAG / CoRAG)**\n### {rag_words} / {corag_words}")
                with c2:
                    st.markdown(f"**Số docs (RAG / CoRAG)**\n### {rag_docs_count} / {corag_docs_count}")
                    st.markdown(f"**Có số liệu (RAG / CoRAG)**\n### {rag_has_num} / {corag_has_num}")
                with c3:
                    st.markdown(f"**Thời gian (RAG / CoRAG)**\n### {r_time:.2f}s / {c_time:.2f}s")
                
                st.caption("⚡ **RAG nhanh:** Trả lời một lần từ context đã retrieve, phù hợp khi câu hỏi ngắn và có đủ dữ kiện trực tiếp.")
                st.caption("🧠 **CoRAG:** Đã đi qua nhiều bước truy hồi để ghép đủ dữ kiện trước khi chốt câu trả lời.")

            # --- LƯU LỊCH SỬ ---
            m_str = f"RAG: {r_time:.2f}s | CoRAG: {c_time:.2f}s" if chat_mode == "So sánh cả hai" else f"Time: {max(r_time, c_time):.2f}s"
            final_display = corag_res if chat_mode == "CoRAG (Đa bước)" else rag_res if chat_mode == "RAG Truyền thống" else f"**[RAG]**:\n{rag_res}\n\n---\n**[CoRAG]**:\n{corag_res}"
            current_session["messages"].append({
                "role": "assistant", 
                "content": final_display,
                "metrics_str": m_str
            })
else:
    st.warning("👈 Hãy tải tài liệu hoặc chọn phiên chat!")

clear_memory()
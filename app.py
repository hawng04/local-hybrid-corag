import streamlit as st
import gc
import time
import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_ollama import OllamaLLM
from langchain_community.retrievers import BM25Retriever
from langchain_classic.retrievers import EnsembleRetriever
from modules.loader import load_and_clean_document
from modules.corag_engine import run_corag

# --- TẦNG HIỂN THỊ ---
st.set_page_config(page_title="SmartDoc AI", layout="wide")
st.title("🤖 SmartDoc AI - Intelligent Document Q&A")

def clear_memory():
    gc.collect()

if "sessions" not in st.session_state:
    st.session_state.sessions = {}
if "active_id" not in st.session_state:
    st.session_state.active_id = None

@st.cache_resource
def init_models():
    embedder = HuggingFaceEmbeddings(
        model_name="sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
    )
    llm = OllamaLLM(model="qwen2.5:1.5b", temperature=0.7)
    return embedder, llm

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
    uploaded_files = st.file_uploader("Chọn PDF/DOCX", type=["pdf", "docx"], accept_multiple_files=True)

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
                    st.session_state.sessions[session_id] = {
                        "messages": [],
                        "retriever": hybrid_r, # Thống nhất tên gọi là retriever
                        "metrics": {"load_time": time.time()-start_load, "embed_time": time.time()-start_embed}
                    }
                    st.session_state.active_id = session_id
                    st.rerun()

    st.divider()
    st.header("📜 Lịch sử phiên")
    for s_id in list(st.session_state.sessions.keys()):
        col1, col2 = st.columns([0.8, 0.2])
        if col1.button(f"📄 {s_id[:15]}", key=f"sel_{s_id}", use_container_width=True):
            st.session_state.active_id = s_id
            st.rerun()
        if col2.button("🗑️", key=f"del_{s_id}"):
            del st.session_state.sessions[s_id]
            if st.session_state.active_id == s_id:
                st.session_state.active_id = None
            st.rerun()

# --- KHU VỰC CHAT ---
if st.session_state.active_id:
    current_session = st.session_state.sessions[st.session_state.active_id]
    st.info(f"Đang chat với: **{st.session_state.active_id}**")

    for message in current_session["messages"]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if "metrics_str" in message: st.caption(message["metrics_str"])

    if user_input := st.chat_input("Hỏi gì đó..."):
        with st.chat_message("user"):
            st.markdown(user_input)
        current_session["messages"].append({"role": "user", "content": user_input})

        with st.chat_message("assistant"):
            # Tạo chat history
            chat_history = ""
            for msg in current_session["messages"][-5:-1]:
                prefix = "Human: " if msg["role"] == "user" else "AI: "
                chat_history += f"{prefix}{msg['content']}\n"

            # Kiểm tra xem có retriever không (fix lỗi file mới tải)
            if "retriever" not in current_session and "vector_store" in current_session:
                 current_session["retriever"] = current_session["vector_store"].as_retriever()

            retriever = current_session.get("retriever")
            
            if not retriever:
                st.error("Không tìm thấy dữ liệu tìm kiếm cho phiên này!")
                st.stop()

            # Chia cột hiển thị
            if chat_mode == "So sánh cả hai":
                col_rag, col_corag = st.columns(2)
                rag_box, corag_box = col_rag.container(), col_corag.container()
            elif chat_mode == "RAG Truyền thống":
                rag_box, corag_box = st.container(), None
            else:
                rag_box, corag_box = None, st.container()

            rag_res, corag_res = "", ""
            r_time, c_time = 0.0, 0.0

            if rag_box:
                with rag_box:
                    if chat_mode == "So sánh cả hai": st.subheader("⚡ RAG")
                    s = time.time()
                    with st.spinner("RAG đang chạy..."):
                        docs = retriever.invoke(user_input)
                        ctx = "\n".join([d.page_content for d in docs])
                        p = f"LỊCH SỬ:\n{chat_history}\nNGỮ CẢNH:\n{ctx}\nCÂU HỎI: {user_input}\nTRẢ LỜI:"
                        rag_res = llm.invoke(p)
                        r_time = time.time() - s
                        st.markdown(rag_res)
                        if docs:
                            with st.expander("🔍 Nguồn trích dẫn chi tiết"):
                                # Chúng ta chỉ lấy tối đa 2 nguồn để giao diện gọn gàng theo ý bạn
                                for i, d in enumerate(docs[:2]):
                                    file_name = d.metadata.get('source_file', 'N/A')
                                    
                                    # Lấy số trang từ metadata (Lưu ý: Metadata thường lưu trang bắt đầu từ 0 nên ta +1)
                                    page_val = d.metadata.get('page', 'N/A')
                                    page_display = f"Trang {page_val + 1}" if isinstance(page_val, int) else "N/A"
                                    
                                    # Hiển thị tiêu đề có kèm số trang
                                    st.markdown(f"**[{i+1}] 📄 {file_name} | 📌 {page_display}**")
                                    
                                    # Làm sạch văn bản (bỏ dấu xuống dòng thừa) và hiển thị một đoạn ngắn
                                    clean_text = d.page_content.replace('\n', ' ')
                                    st.info(f"_{clean_text[:300]}..._")

            if corag_box:
                with corag_box:
                    if chat_mode == "So sánh cả hai": st.subheader("🧠 CoRAG")
                    s = time.time()
                    st_p = st.empty()
                    def cb(sd): 
                        stage_info = sd.get('stage', 'đang xử lý')
                        step_info = sd.get('step', '?')
                        with st_p: 
                            st.caption(f"🔍 Bước {step_info}: {stage_info}...")
                    corag_data = run_corag(question=f"{chat_history}\n{user_input}", retriever=retriever, llm=llm, max_steps=max_steps, step_callback=cb)
                    corag_res = corag_data.get("answer", "")
                    c_time = time.time() - s
                    st_p.empty()
                    st.markdown(corag_res)

            # Lưu vào lịch sử
            m_str = f"RAG: {r_time:.2f}s | CoRAG: {c_time:.2f}s" if chat_mode == "So sánh cả hai" else f"Time: {max(r_time, c_time):.2f}s"
            current_session["messages"].append({
                "role": "assistant", 
                "content": corag_res if chat_mode == "CoRAG (Đa bước)" else rag_res if chat_mode == "RAG Truyền thống" else f"**[RAG]**:\n{rag_res}\n\n---\n**[CoRAG]**:\n{corag_res}",
                "metrics_str": m_str
            })
else:
    st.warning("👈 Hãy tải tài liệu hoặc chọn phiên chat!")

clear_memory()
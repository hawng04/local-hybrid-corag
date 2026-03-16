import streamlit as st
import gc
import os
from langchain_community.document_loaders import PDFPlumberLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_ollama import OllamaLLM

# --- TẦNG HIỂN THỊ ---
st.set_page_config(page_title="SmartDoc AI", layout="wide")
st.title("🤖 SmartDoc AI - Intelligent Document Q&A")

# --- GIẢI PHÓNG BỘ NHỚ ---
def clear_memory():
    gc.collect()

# --- KHỞI TẠO TRẠNG THÁI HỆ THỐNG ---
if "sessions" not in st.session_state:
    st.session_state.sessions = {}  # Lưu: {file_id: {"messages": [], "vector_store": object}}
if "active_id" not in st.session_state:
    st.session_state.active_id = None

# --- TẦNG MÔ HÌNH ---
@st.cache_resource
def init_models():
    embedder = HuggingFaceEmbeddings(
        model_name="sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
    )
    llm = OllamaLLM(model="qwen2.5:1.5b", temperature=0.7)
    return embedder, llm

embedder, llm = init_models()

# --- SIDEBAR: QUẢN LÝ PHIÊN CHAT ---
with st.sidebar:
    st.header("📜 Lịch sử phiên chat")
    
    # Hiển thị danh sách các tài liệu đã từng tải lên
    session_ids = list(st.session_state.sessions.keys())
    for s_id in session_ids:
        col1, col2 = st.columns([0.8, 0.2])
        
        # Nút chọn phiên chat
        if col1.button(f"📄 {s_id[:15]}...", key=f"select_{s_id}"):
            st.session_state.active_id = s_id
            clear_memory()
            st.rerun()
            
        # Nút xóa phiên chat
        if col2.button("🗑️", key=f"del_{s_id}"):
            del st.session_state.sessions[s_id]
            if st.session_state.active_id == s_id:
                st.session_state.active_id = None
            clear_memory()
            st.rerun()

    st.divider()
    st.header("📁 Tải tài liệu mới")
    uploaded_file = st.file_uploader("Chọn file PDF hoặc DOCX", type=["pdf", "docx"])

    if uploaded_file:
        file_id = uploaded_file.name
        if file_id not in st.session_state.sessions:
            with st.spinner("Đang phân tích tài liệu mới..."):
                # Lưu file tạm
                with open("temp.pdf", "wb") as f:
                    f.write(uploaded_file.getbuffer())
                
                # Xử lý nạp dữ liệu
                loader = PDFPlumberLoader("temp.pdf")
                data = loader.load()
                
                # Chia nhỏ văn bản
                text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
                chunks = text_splitter.split_documents(data)
                
                # Tạo kho vector và lưu vào session riêng
                v_store = FAISS.from_documents(chunks, embedder)
                
                st.session_state.sessions[file_id] = {
                    "messages": [],
                    "vector_store": v_store
                }
            st.session_state.active_id = file_id
            st.success("Đã thêm vào danh sách chat!")
            st.rerun()

# --- KHU VỰC HIỂN THỊ NỘI DUNG CHAT ---
if st.session_state.active_id:
    current_session = st.session_state.sessions[st.session_state.active_id]
    st.info(f"Đang chat với: **{st.session_state.active_id}**")

    # Hiển thị lịch sử tin nhắn của phiên hiện tại
    for message in current_session["messages"]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Ô nhập câu hỏi
    if user_input := st.chat_input("Hỏi gì đó về tài liệu này..."):
        # 1. Hiển thị tin nhắn người dùng
        with st.chat_message("user"):
            st.markdown(user_input)
        current_session["messages"].append({"role": "user", "content": user_input})

        # 2. Xử lý câu trả lời từ AI
        with st.chat_message("assistant"):
            with st.spinner("AI đang tìm câu trả lời..."):
                # Truy xuất từ vector store của phiên hiện tại
                v_store = current_session["vector_store"]
                docs = v_store.similarity_search(user_input, k=3)
                context = "\n\n".join([d.page_content for d in docs])

                # Nhận diện ngôn ngữ
                vn_chars = 'áàảãạăắằẳẵặâấầẩẫậéèẻẽẹêếềểễệíìỉĩịóòỏõọôốồổỗộơớờởỡợúùủũụưứừửữựýỳỷỹỵđ'
                is_vn = any(c in user_input.lower() for c in vn_chars)

                if is_vn:
                    prompt = f"Ngữ cảnh: {context}\n\nCâu hỏi: {user_input}\nTrả lời bằng tiếng Việt:"
                else:
                    prompt = f"Context: {context}\n\nQuestion: {user_input}\nAnswer:"

                # Sinh phản hồi
                response = llm.invoke(prompt)
                st.markdown(response)
                
                # Hiển thị nguồn trích dẫn
                with st.expander("🔍 Nguồn trích dẫn"):
                    for d in docs:
                        st.write(f"- {d.page_content[:200]}... (Trang: {d.metadata.get('page', 'N/A')})")

        # Lưu phản hồi vào lịch sử phiên
        current_session["messages"].append({"role": "assistant", "content": response})
else:
    st.warning("👈 Vui lòng tải tài liệu hoặc chọn một phiên chat cũ ở thanh bên trái.")

# Giải phóng bộ nhớ sau mỗi lần chạy script
clear_memory()
import streamlit as st
from langchain_community.document_loaders import PDFPlumberLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.llms import Ollama

# --- TẦNG HIỂN THỊ (Presentation Layer) --- 
st.set_page_config(page_title="SmartDoc AI", layout="wide")
st.title("🤖 SmartDoc AI - Intelligent Document Q&A")

# --- TẦNG MÔ HÌNH (Model Layer) ---
@st.cache_resource
def init_models():
    # Sử dụng MPNet cho tiếng Việt (768 chiều) 
    embedder = HuggingFaceEmbeddings(
        model_name="sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
    )
    # Kết nối với Qwen2.5 qua Ollama
    llm = Ollama(model="qwen2.5:7b", temperature=0.7)
    return embedder, llm

embedder, llm = init_models()

# --- TẦNG ỨNG DỤNG (Application Layer) --- 
with st.sidebar:
    st.header("📁 Quản lý tài liệu")
    uploaded_file = st.file_uploader("Tải lên PDF", type="pdf") 
    
    # Nơi Thành viên 2 sẽ thêm nút "Clear History" 
    if st.button("Xóa lịch sử"):
        st.session_state.messages = []

# Xử lý file khi người dùng upload
if uploaded_file:
    with st.spinner("Đang phân tích tài liệu..."):
        # 1. Load PDF 
        with open("temp.pdf", "wb") as f:
            f.write(uploaded_file.getbuffer())
        loader = PDFPlumberLoader("temp.pdf")
        data = loader.load()

        # 2. Split text (Thành viên 4 có thể tùy chỉnh thông số ở đây) 
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
        chunks = text_splitter.split_documents(data)

        # 3. Vector Store (Data Layer)
        vector_store = FAISS.from_documents(chunks, embedder)
        st.success("Tài liệu đã sẵn sàng!")

# --- KHU VỰC HỎI ĐÁP ---
user_input = st.text_input("Đặt câu hỏi về tài liệu:")

if user_input and uploaded_file:
    # 1. Tìm kiếm đoạn văn liên quan (Top k=3) 
    docs = vector_store.similarity_search(user_input, k=3)
    context = "\n".join([d.page_content for d in docs])

    # 2. Xử lý đa ngôn ngữ (Prompt Engineering) 
    vietnamese_chars = 'áàảãạăắằẳẵặâấầẩẫậéèẻẽẹêếềểễệíìỉĩịóòỏõọôốồổỗộơớờởỡợúùủũụưứừửữựýỳỷỹỵđ'
    is_vn = any(c in user_input.lower() for c in vietnamese_chars) 

    if is_vn:
        prompt = f"Ngữ cảnh: {context}\n\nCâu hỏi: {user_input}\nTrả lời bằng tiếng Việt:" 
    else:
        prompt = f"Context: {context}\n\nQuestion: {user_input}\nAnswer:" 

    # 3. LLM Inference 
    response = llm.invoke(prompt)
    st.markdown(f"**Trả lời:**\n{response}")
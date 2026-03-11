import streamlit as st
from langchain_community.document_loaders import PDFPlumberLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.llms import Ollama

# 1. Cấu hình giao diện (Presentation Layer) [cite: 122]
st.set_page_config(page_title="SmartDoc AI", layout="wide")
st.title("🤖 SmartDoc AI - Intelligent Document Q&A")

# 2. Khởi tạo Models (Model Layer) [cite: 134, 135]
@st.cache_resource
def load_models():
    # Sử dụng paraphrase-multilingual-mpnet-base-v2 cho tiếng Việt [cite: 195, 202]
    embedder = HuggingFaceEmbeddings(
        model_name="sentence-transformers/paraphrase-multilingual-mpnet-base-v2",
        model_kwargs={'device': 'cpu'}
    )
    # Kết nối với Qwen2.5 qua Ollama [cite: 224]
    llm = Ollama(model="qwen2.5:7b", temperature=0.7)
    return embedder, llm

embedder, llm = load_models()

# 3. Sidebar - Nơi Thành viên 2 & 4 sẽ phát triển thêm [cite: 389, 595]
with st.sidebar:
    st.header("Cài đặt & Lịch sử")
    uploaded_file = st.file_uploader("Tải lên tài liệu PDF", type="pdf") [cite: 410]

# 4. Logic xử lý (Application Layer) [cite: 126, 140]
if uploaded_file:
    # Lưu tạm file và xử lý
    with open("temp.pdf", "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    # Bước này Thành viên 3 sẽ tối ưu hóa (thêm DOCX, citation) [cite: 587, 609]
    loader = PDFPlumberLoader("temp.pdf") [cite: 161]
    docs = loader.load()
    
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100) [cite: 173, 174, 176]
    chunks = text_splitter.split_documents(docs)
    
    # Tạo Vector Store (Data Layer) [cite: 130, 213]
    vector_store = FAISS.from_documents(chunks, embedder)
    st.success("Đã xử lý tài liệu xong!")

    # 5. Khu vực hỏi đáp [cite: 510]
    user_query = st.text_input("Nhập câu hỏi của bạn về tài liệu:")
    if user_query:
        # Tìm kiếm và trả lời [cite: 149]
        docs_relevant = vector_store.similarity_search(user_query, k=3) [cite: 219]
        context = "\n".join([d.page_content for d in docs_relevant])
        
        # Prompt mẫu hỗ trợ tiếng Việt [cite: 240, 242]
        prompt = f"Sử dụng ngữ cảnh sau để trả lời: {context}\n\nCâu hỏi: {user_query}"
        response = llm.invoke(prompt)
        st.write("### Trả lời:")
        st.write(response)
import os
from langchain_community.document_loaders import PDFPlumberLoader, Docx2txtLoader

def load_and_clean_document(uploaded_file):
    """Lưu file tạm, đọc nội dung, và xóa file tạm ngay lập tức."""
    file_name = uploaded_file.name
    ext = file_name.split('.')[-1].lower()
    temp_path = f"temp_{file_name}"
    
    # 1. Ghi file tạm ra ổ cứng
    with open(temp_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
        
    try:
        # 2. Chọn Loader phù hợp
        if ext == "pdf":
            docs = PDFPlumberLoader(temp_path).load()
        elif ext == "docx":
            docs = Docx2txtLoader(temp_path).load()
            # File Word không phân trang rõ như PDF, nên cần gán N/A
            for d in docs: d.metadata['page'] = 'N/A'
        else:
            return None
        return docs
    finally:
        # 3. Dọn dẹp rác hệ thống
        if os.path.exists(temp_path):
            os.remove(temp_path)
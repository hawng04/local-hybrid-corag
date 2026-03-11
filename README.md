🤖 SmartDoc AI - Intelligent Document Q&A System
Dự án bài tập lớn môn Phát triển phần mềm mã nguồn mở (OSSD). Hệ thống cho phép người dùng tải lên tài liệu và đặt câu hỏi dựa trên nội dung tài liệu sử dụng công nghệ RAG (Retrieval-Augmented Generation).

🛠 1. Yêu cầu hệ thống (Prerequisites)
Trước khi cài đặt, hãy đảm bảo máy tính của bạn đã có:
Python 3.8 trở lên (Khuyên dùng bản ổn định 3.10 hoặc 3.11).
Ollama: Công cụ chạy mô hình AI offline.
Git: Để clone dự án từ GitHub.

🚀 2. Các bước cài đặt chi tiết
Bước 1: Tải Mô hình AI (Quan trọng)
Mở Terminal của máy tính (CMD hoặc PowerShell) và chạy lệnh sau để tải "bộ não" của dự án:
PowerShell
ollama pull qwen2.5:7b

(Đợi cho đến khi báo thành công 100%).
Bước 2: Khởi tạo Môi trường ảo (Virtual Environment)
Mở thư mục dự án trong VS Code, mở Terminal và chạy:
PowerShell
python -m venv venv

Bước 3: Kích hoạt Môi trường ảo
Windows (PowerShell): .\venv\Scripts\activate.
macOS/Linux: source venv/bin/activate.
Bước 4: Cài đặt các thư viện cần thiết
Khi Terminal đã hiện chữ (venv), hãy chạy lệnh cài đặt tất cả thư viện:
PowerShell
pip install streamlit langchain langchain-community faiss-cpu sentence-transformers pdfplumber pypdf python-docx torch


🖥 3. Hướng dẫn chạy dự án
Sau khi đã cài đặt xong, mỗi lần muốn chạy app, bạn chỉ cần gõ lệnh:
PowerShell
python -m streamlit run app.py

Hệ thống sẽ tự động mở trình duyệt tại địa chỉ http://localhost:8501


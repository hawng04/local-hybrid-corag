tc2_dataset = [
    {
        "query": "Kiến trúc Monolithic (nguyên khối) được định nghĩa như thế nào?",
        "expected_doc_snippet": "một khối thống nhất"
    },
    {
        "query": "Trong kiến trúc Monolithic, các thành phần giao diện người dùng, xử lý nghiệp vụ và truy cập dữ liệu được quản lý ra sao?",
        "expected_doc_snippet": "gộp chung trong một source code duy nhất"
    },
    {
        "query": "Đặc điểm triển khai (deployment) nổi bật nhất của ứng dụng Monolithic là gì?",
        "expected_doc_snippet": "triển khai toàn bộ ứng dụng cùng một lúc"
    },
    {
        "query": "Ưu điểm lớn nhất của kiến trúc Monolithic trong giai đoạn đầu phát triển dự án là gì?",
        "expected_doc_snippet": "đơn giản và dễ phát triển"
    },
    {
        "query": "Việc kiểm thử (testing) từ đầu đến cuối (End-to-End) trên hệ thống Monolithic thường có đặc điểm gì?",
        "expected_doc_snippet": "dễ dàng thực hiện hơn"
    },
    {
        "query": "Tại sao việc gỡ lỗi (debugging) trong ứng dụng nguyên khối thường đơn giản hơn so với hệ thống phân tán?",
        "expected_doc_snippet": "dễ dàng theo dõi luồng thực thi trong cùng một bộ nhớ"
    },
    {
        "query": "Khi một ứng dụng Monolithic ngày càng lớn lên (scale up), nhược điểm lớn nhất mà đội ngũ phát triển gặp phải là gì?",
        "expected_doc_snippet": "khó khăn trong việc bảo trì và nâng cấp"
    },
    {
        "query": "Trong kiến trúc Monolithic, nếu một module nhỏ bị lỗi bộ nhớ (memory leak), điều gì có thể xảy ra với toàn bộ hệ thống?",
        "expected_doc_snippet": "làm sập toàn bộ ứng dụng"
    },
    {
        "query": "Việc áp dụng một công nghệ mới hoặc ngôn ngữ lập trình mới vào hệ thống Monolithic hiện tại gặp phải rào cản gì?",
        "expected_doc_snippet": "phải viết lại toàn bộ hệ thống"
    },
    {
        "query": "Kiến trúc Microservices được thiết kế dựa trên nguyên lý cốt lõi nào?",
        "expected_doc_snippet": "chia nhỏ ứng dụng thành các dịch vụ độc lập"
    },
    {
        "query": "Trong Microservices, các dịch vụ riêng lẻ giao tiếp với nhau thông qua phương thức nào?",
        "expected_doc_snippet": "qua mạng, thường dùng API (như REST hoặc gRPC)"
    },
    {
        "query": "Ưu điểm nổi trội của Microservices so với Monolithic khi cần đáp ứng lượng truy cập tăng vọt ở một chức năng cụ thể là gì?",
        "expected_doc_snippet": "khả năng mở rộng độc lập từng dịch vụ"
    },
    {
        "query": "Sự tự chủ về mặt công nghệ (Technology Heterogeneity) trong Microservices mang lại lợi ích gì cho các nhóm phát triển?",
        "expected_doc_snippet": "tự do lựa chọn ngôn ngữ và cơ sở dữ liệu phù hợp nhất cho từng dịch vụ"
    },
    {
        "query": "Tính chịu lỗi (Fault Isolation) của hệ thống Microservices hoạt động như thế nào khi một dịch vụ bị sập?",
        "expected_doc_snippet": "các dịch vụ khác vẫn tiếp tục hoạt động bình thường"
    },
    {
        "query": "Kiến trúc Microservices ảnh hưởng như thế nào đến việc tổ chức các nhóm phát triển (development teams)?",
        "expected_doc_snippet": "cho phép tổ chức thành các nhóm nhỏ, độc lập và đa chức năng"
    },
    {
        "query": "Khó khăn lớn nhất khi quản lý dữ liệu trong hệ thống phân tán Microservices là gì?",
        "expected_doc_snippet": "đảm bảo tính nhất quán của dữ liệu (Data consistency)"
    },
    {
        "query": "Sự phức tạp trong việc triển khai Microservices đòi hỏi đội ngũ vận hành phải áp dụng quy trình gì?",
        "expected_doc_snippet": "tự động hóa CI/CD mạnh mẽ"
    },
    {
        "query": "Nhược điểm về hiệu suất giao tiếp (Network Latency) trong Microservices xảy ra do đâu?",
        "expected_doc_snippet": "phải gọi qua mạng thay vì gọi hàm trực tiếp trong bộ nhớ"
    },
    {
        "query": "Để giải quyết vấn đề theo dõi luồng yêu cầu (request) đi qua nhiều dịch vụ trong Microservices, người ta thường dùng kỹ thuật nào?",
        "expected_doc_snippet": "Distributed Tracing"
    },
    {
        "query": "Dựa vào tài liệu, kiến trúc Monolithic thường được khuyến nghị sử dụng cho đối tượng nào?",
        "expected_doc_snippet": "các dự án startup hoặc ứng dụng có quy mô nhỏ"
    },
#     {
#         "query": "Khi một công ty có nhiều nhóm phát triển và ứng dụng có độ phức tạp nghiệp vụ rất cao, họ nên ưu tiên kiến trúc nào?",
#         "expected_doc_snippet": "Microservices"
#     },
#     {
#         "query": "Chiến lược phổ biến nhất để chuyển đổi từ hệ thống Monolithic cũ sang Microservices được gọi là gì?",
#         "expected_doc_snippet": "Strangler Fig Pattern"
#     },
#     {
#         "query": "Thành phần nào đóng vai trò là điểm vào (entry point) duy nhất cho các client khi giao tiếp với hệ thống Microservices?",
#         "expected_doc_snippet": "API Gateway"
#     },
#     {
#         "query": "Cơ sở dữ liệu trong hệ thống Monolithic thường có thiết kế như thế nào?",
#         "expected_doc_snippet": "một cơ sở dữ liệu quan hệ duy nhất và dùng chung"
#     },
#     {
#         "query": "Nguyên tắc thiết kế cơ sở dữ liệu được khuyến nghị nhất cho hệ thống Microservices là gì?",
#         "expected_doc_snippet": "Mỗi dịch vụ sở hữu một cơ sở dữ liệu riêng (Database per service)"
#     },
#     {
#         "query": "Sự phụ thuộc lẫn nhau (Coupling) giữa các module trong Monolithic thường ở mức độ nào?",
#         "expected_doc_snippet": "phụ thuộc chặt chẽ (Tight coupling)"
#     },
#     {
#         "query": "Sự phụ thuộc lẫn nhau giữa các dịch vụ trong Microservices nên được thiết kế ở mức độ nào?",
#         "expected_doc_snippet": "phụ thuộc lỏng lẻo (Loose coupling)"
#     },
#     {
#         "query": "Nếu muốn thay đổi một dòng text trên giao diện của ứng dụng Monolithic, nhà phát triển phải thực hiện bước nào để đưa lên production?",
#         "expected_doc_snippet": "phải build và triển khai lại toàn bộ ứng dụng"
#     },
#     {
#         "query": "Khả năng tái sử dụng mã (Code reusability) trong kiến trúc Microservices được thực hiện chủ yếu qua hình thức nào?",
#         "expected_doc_snippet": "đóng gói thành các thư viện dùng chung hoặc gọi qua API"
#     },
#     {
#         "query": "Rủi ro lớn nhất khi thiết kế Microservices sai cách, khiến chúng gọi nhau quá nhiều và tạo thành một mớ bòng bong được gọi là gì?",
#         "expected_doc_snippet": "Distributed Monolith (Monolithic phân tán)"
#     },
#     {
#         "query": "Mô hình giao tiếp bất đồng bộ (Asynchronous) trong Microservices thường dựa trên công nghệ nào?",
#         "expected_doc_snippet": "Message Broker (như RabbitMQ, Kafka)"
#     },
#     {
#         "query": "Việc kiểm thử tích hợp (Integration Testing) trong Microservices khó khăn hơn vì lý do gì?",
#         "expected_doc_snippet": "sự phụ thuộc vào nhiều dịch vụ chạy môi trường khác nhau"
#     },
#     {
#         "query": "Chi phí cơ sở hạ tầng (Infrastructure cost) ban đầu của Microservices so với Monolithic thường như thế nào?",
#         "expected_doc_snippet": "cao hơn do yêu cầu nhiều máy chủ ảo hoặc container"
#     },
#     {
#         "query": "Đặc tính 'Continuous Deployment' phù hợp và dễ thực hiện nhất trên kiến trúc nào?",
#         "expected_doc_snippet": "Microservices"
#     },
#     {
#         "query": "Khi một ứng dụng Monolithic cần chịu tải cao hơn, phương pháp mở rộng phần cứng (Scale) phổ biến nhất là gì?",
#         "expected_doc_snippet": "Scale up (Tăng cấu hình máy chủ)"
#     },
#     {
#         "query": "Kiến trúc nào đòi hỏi đội ngũ lập trình viên (Developers) phải có kỹ năng cao về hệ thống phân tán và DevOps?",
#         "expected_doc_snippet": "Microservices"
#     },
#     {
#         "query": "Nếu hệ thống bị quá tải ở module 'Thanh toán', trong kiến trúc Monolithic ta phải xử lý mở rộng như thế nào?",
#         "expected_doc_snippet": "nhân bản toàn bộ ứng dụng lên nhiều máy chủ"
#     },
#     {
#         "query": "Việc quản lý cấu hình (Configuration Management) trong hệ thống Microservices thường được giải quyết bằng cách nào?",
#         "expected_doc_snippet": "sử dụng máy chủ quản lý cấu hình tập trung (Centralized Configuration Server)"
#     },
#     {
#         "query": "Thách thức về mặt bảo mật (Security) trong Microservices tăng lên là do yếu tố nào?",
#         "expected_doc_snippet": "diện tích bề mặt tấn công rộng hơn do có nhiều điểm giao tiếp API"
#     },
#     {
#         "query": "Việc cấp quyền và xác thực (Authentication/Authorization) trong Microservices thường được xử lý thông qua đâu để tránh lặp lại code?",
#         "expected_doc_snippet": "API Gateway hoặc một dịch vụ xác thực tập trung (Identity Provider)"
#     },
#     {
#         "query": "Kiến trúc nào gặp rủi ro lớn hơn về tình trạng 'Shadow IT' (phát triển ngoài tầm kiểm soát của tổ chức)?",
#         "expected_doc_snippet": "Microservices"
#     },
#     {
#         "query": "Quản lý Transaction đi qua nhiều dịch vụ trong Microservices thường áp dụng mẫu thiết kế (Pattern) nào thay cho 2PC?",
#         "expected_doc_snippet": "Saga Pattern"
#     },
#     {
#         "query": "Pattern nào được sử dụng để ngăn chặn hiệu ứng domino (lỗi dây chuyền) khi một service trong hệ thống bị quá tải?",
#         "expected_doc_snippet": "Circuit Breaker"
#     },
#     {
#         "query": "Thời gian khởi động (Startup time) của một ứng dụng Monolithic lớn so với một Microservice thường như thế nào?",
#         "expected_doc_snippet": "chậm hơn rất nhiều"
#     },
#     {
#         "query": "Công nghệ nào thường đóng vai trò xương sống (backbone) cho việc triển khai ứng dụng Microservices ngày nay?",
#         "expected_doc_snippet": "Containerization (Docker) và Orchestration (Kubernetes)"
#     },
#     {
#         "query": "Trong mô hình Monolithic, việc onboarding (đào tạo) cho một lập trình viên mới gặp khó khăn gì?",
#         "expected_doc_snippet": "phải mất nhiều thời gian để hiểu toàn bộ khối code khổng lồ"
#     },
#     {
#         "query": "Việc onboarding cho lập trình viên mới trong dự án Microservices có ưu điểm gì?",
#         "expected_doc_snippet": "nhanh chóng vì họ chỉ cần tập trung vào nghiệp vụ của dịch vụ được giao"
#     },
#     {
#         "query": "Hạn chế lớn nhất khi thực hiện các phép join dữ liệu phức tạp (Complex queries) trong kiến trúc Microservices là gì?",
#         "expected_doc_snippet": "dữ liệu nằm rải rác ở nhiều cơ sở dữ liệu khác nhau"
#     },
#     {
#         "query": "Giải pháp CQRS (Command Query Responsibility Segregation) trong Microservices giải quyết vấn đề gì?",
#         "expected_doc_snippet": "tách biệt quá trình đọc và ghi dữ liệu để tối ưu hiệu suất truy vấn"
#     },
#     {
#         "query": "Kết luận cốt lõi khi lựa chọn giữa hai kiến trúc là gì?",
#         "expected_doc_snippet": "không có kiến trúc nào là 'viên đạn bạc', phải phụ thuộc vào bài toán cụ thể của doanh nghiệp"
#     }
]


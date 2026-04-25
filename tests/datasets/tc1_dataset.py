tc1_dataset = [
    {
        "query": "Để tiến hành cài đặt AD DS, công cụ quản lý nào trên Windows Server được sử dụng đầu tiên?",
        "expected_doc_snippet": "Server Manager"
    },
    {
        "query": "Trước khi cài đặt Domain Controller, địa chỉ IP của máy chủ nên được cấu hình là loại nào?",
        "expected_doc_snippet": "IP tĩnh"
    },
    {
        "query": "Hành động nào cần thực hiện đối với tên máy tính (Computer Name) trước khi triển khai AD DS?",
        "expected_doc_snippet": "Đổi tên máy tính"
    },
    {
        "query": "Loại cài đặt (Installation Type) mặc định khi thêm Role AD DS là gì?",
        "expected_doc_snippet": "Role-based or feature-based installation"
    },
    {
        "query": "Role nào cần được check chọn trong danh sách Server Roles để cài đặt?",
        "expected_doc_snippet": "Active Directory Domain Services"
    },
    {
        "query": "Tùy chọn nào được tự động thêm vào khi chọn cài đặt role AD DS?",
        "expected_doc_snippet": "Add Features"
    },
    {
        "query": "Nút nào được nhấn ở bước cuối cùng của wizard để bắt đầu quá trình cài đặt role?",
        "expected_doc_snippet": "Install"
    },
    {
        "query": "Sau khi cài đặt xong role AD DS, liên kết nào xuất hiện để bắt đầu cấu hình hệ thống?",
        "expected_doc_snippet": "Promote this server to a domain controller"
    },
    {
        "query": "Trong quá trình Deployment Configuration, nếu đây là DC đầu tiên của hệ thống, ta chọn tùy chọn nào?",
        "expected_doc_snippet": "Add a new forest"
    },
    {
        "query": "Tùy chọn 'Add a domain controller to an existing domain' được sử dụng với mục đích gì?",
        "expected_doc_snippet": "Thêm DC vào domain đã có"
    },
    {
        "query": "Root domain name được nhập vào cần tuân theo định dạng nào?",
        "expected_doc_snippet": "FQDN"
    },
    {
        "query": "Mức chức năng của toàn bộ hệ thống rừng được gọi là gì?",
        "expected_doc_snippet": "Forest functional level"
    },
    {
        "query": "Mức chức năng của tên miền hiện tại được gọi là gì?",
        "expected_doc_snippet": "Domain functional level"
    },
    {
        "query": "Dịch vụ phân giải tên miền nào bắt buộc phải có và thường cài đặt kèm với AD DS?",
        "expected_doc_snippet": "DNS Server"
    },
    {
        "query": "DC đầu tiên trong một forest bắt buộc phải giữ vai trò gì?",
        "expected_doc_snippet": "Global Catalog"
    },
    {
        "query": "DSRM trong bước cấu hình Domain Controller Options là viết tắt của từ gì?",
        "expected_doc_snippet": "Directory Services Restore Mode"
    },
    {
        "query": "Mật khẩu DSRM được sử dụng trong trường hợp nào?",
        "expected_doc_snippet": "Khôi phục dịch vụ thư mục"
    },
    {
        "query": "Có thể bỏ qua cảnh báo 'A delegation for this DNS server cannot be created' nếu điều kiện gì xảy ra?",
        "expected_doc_snippet": "Chưa có vùng DNS được cấu hình trước đó"
    },
    {
        "query": "NetBIOS domain name do hệ thống tự sinh ra có độ dài tối đa là bao nhiêu ký tự?",
        "expected_doc_snippet": "15 ký tự"
    },
    {
        "query": "Đường dẫn mặc định lưu trữ cơ sở dữ liệu (Database folder) của AD DS là gì?",
        "expected_doc_snippet": "C:\\Windows\\NTDS"
    },
    # {
    #     "query": "Đường dẫn mặc định lưu trữ tệp nhật ký (Log files) của AD DS là gì?",
    #     "expected_doc_snippet": "C:\\Windows\\NTDS"
    # },
    # {
    #     "query": "Đường dẫn mặc định lưu trữ thư mục hệ thống của AD DS là gì?",
    #     "expected_doc_snippet": "C:\\Windows\\SYSVOL"
    # },
    # {
    #     "query": "Thư mục SYSVOL chủ yếu được sử dụng để lưu trữ những thành phần nào?",
    #     "expected_doc_snippet": "Group Policy objects và scripts"
    # },
    # {
    #     "query": "Tên của tệp cơ sở dữ liệu chính của Active Directory là gì?",
    #     "expected_doc_snippet": "NTDS.DIT"
    # },
    # {
    #     "query": "Giai đoạn hệ thống tự động kiểm tra xem máy chủ có đủ điều kiện để nâng cấp lên DC không gọi là gì?",
    #     "expected_doc_snippet": "Prerequisites Check"
    # },
    # {
    #     "query": "Thông báo nào xuất hiện khi máy chủ đáp ứng mọi điều kiện nâng cấp AD DS?",
    #     "expected_doc_snippet": "All prerequisite checks passed successfully"
    # },
    # {
    #     "query": "Sau khi nhấn Install và hoàn tất việc nâng cấp Domain Controller, máy chủ sẽ tự động làm gì?",
    #     "expected_doc_snippet": "Khởi động lại"
    # },
    # {
    #     "query": "Định dạng mặc định để đăng nhập bằng tài khoản Administrator vào domain sau khi khởi động lại là gì?",
    #     "expected_doc_snippet": "NetBIOS_Domain_Name\\Administrator"
    # },
    # {
    #     "query": "Quá trình hạ cấp một Domain Controller về lại máy chủ bình thường được gọi là gì?",
    #     "expected_doc_snippet": "Demote"
    # },
    # {
    #     "query": "Lệnh cmd nào thường được dùng để kiểm tra xem DNS có phân giải đúng domain hay không?",
    #     "expected_doc_snippet": "nslookup"
    # },
    # {
    #     "query": "Nhóm bảo mật mặc định nào có quyền hạn cao nhất trong một domain?",
    #     "expected_doc_snippet": "Domain Admins"
    # },
    # {
    #     "query": "Nhóm bảo mật nào có quyền hạn cao nhất trên toàn bộ forest?",
    #     "expected_doc_snippet": "Enterprise Admins"
    # },
    # {
    #     "query": "Công cụ quản lý người dùng, máy tính và các nhóm trong AD DS có tên là gì?",
    #     "expected_doc_snippet": "Active Directory Users and Computers"
    # },
    # {
    #     "query": "Công cụ nào được sử dụng để quản lý các chính sách nhóm (GPO)?",
    #     "expected_doc_snippet": "Group Policy Management Console"
    # },
    # {
    #     "query": "Công cụ nào dùng để quản lý các site và cấu hình đồng bộ (replication)?",
    #     "expected_doc_snippet": "Active Directory Sites and Services"
    # },
    # {
    #     "query": "Công cụ nào cung cấp giao diện hiện đại hơn thay thế dần cho ADUC để quản lý đối tượng AD?",
    #     "expected_doc_snippet": "Active Directory Administrative Center"
    # },
    # {
    #     "query": "Giao thức xác thực mặc định và an toàn nhất được sử dụng trong Active Directory là gì?",
    #     "expected_doc_snippet": "Kerberos"
    # },
    # {
    #     "query": "Giao thức nào được AD DS sử dụng để truy vấn và sửa đổi dữ liệu hệ thống thư mục?",
    #     "expected_doc_snippet": "LDAP"
    # },
    # {
    #     "query": "Cổng kết nối (Port) mặc định của giao thức LDAP là bao nhiêu?",
    #     "expected_doc_snippet": "389"
    # },
    # {
    #     "query": "Cổng kết nối (Port) mặc định của giao thức LDAPS (LDAP over SSL) là bao nhiêu?",
    #     "expected_doc_snippet": "636"
    # },
    # {
    #     "query": "Trung tâm phân phối khóa trong giao thức Kerberos được gọi tắt là gì?",
    #     "expected_doc_snippet": "KDC"
    # },
    # {
    #     "query": "Tên gọi của mô hình triển khai nếu công ty muốn xây dựng hệ thống AD DS có khả năng chịu lỗi (chết 1 server vẫn chạy)?",
    #     "expected_doc_snippet": "Additional Domain Controller"
    # },
    # {
    #     "query": "Có thể sử dụng môi trường nào thay thế GUI để cài đặt và cấu hình AD DS nhanh chóng hơn?",
    #     "expected_doc_snippet": "PowerShell"
    # },
    # {
    #     "query": "Lệnh PowerShell dùng để cài đặt Role AD DS là gì?",
    #     "expected_doc_snippet": "Install-WindowsFeature -Name AD-Domain-Services"
    # },
    # {
    #     "query": "Tính năng nào cho phép cấu hình một máy chủ từ xa thông qua Server Manager?",
    #     "expected_doc_snippet": "Remote Server Administration Tools"
    # },
    # {
    #     "query": "Một forest mới tạo ra sẽ có bao nhiêu domain mặc định ở mức root?",
    #     "expected_doc_snippet": "1"
    # },
    # {
    #     "query": "Phân vùng (Partition) nào trong cơ sở dữ liệu AD chứa thông tin về cấu trúc logic của toàn bộ forest?",
    #     "expected_doc_snippet": "Configuration Partition"
    # },
    # {
    #     "query": "Phân vùng (Partition) nào chứa định nghĩa các lớp (classes) và thuộc tính (attributes) của AD?",
    #     "expected_doc_snippet": "Schema Partition"
    # },
    # {
    #     "query": "Có thể đổi mật khẩu DSRM sau khi đã cài đặt xong AD DS không?",
    #     "expected_doc_snippet": "Có"
    # },
    # {
    #     "query": "Lệnh nào được dùng trên giao diện command line để thay đổi mật khẩu DSRM?",
    #     "expected_doc_snippet": "ntdsutil"
    # }
]


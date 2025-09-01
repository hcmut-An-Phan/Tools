# Công cụ Trích xuất Dữ liệu Tồn kho từ Hình ảnh
Đây là một công cụ sử dụng giao diện đồ họa (GUI) được thiết kế để tự động hóa việc trích xuất dữ liệu từ các hình ảnh chụp màn hình của phần mềm quản lý tồn kho và chuyển đổi chúng thành một tệp CSV duy nhất, có cấu trúc. Công cụ này sử dụng sức mạnh của Google Gemini AI để nhận dạng và bóc tách dữ liệu bảng một cách thông minh.

# Tính năng chính
Trích xuất thông minh: Tự động xác định bảng dữ liệu chính trong ảnh và bỏ qua các yếu tố gây nhiễu xung quanh (menu, cửa sổ khác, v.v.).
Xử lý hàng loạt: Xử lý tất cả các tệp ảnh (.png, .jpg, .jpeg, v.v.) trong một thư mục đã chọn.
Tổng hợp dữ liệu: Gộp dữ liệu từ nhiều hình ảnh vào một tệp CSV duy nhất.
Giao diện thân thiện: Giao diện đồ họa đơn giản, dễ sử dụng cho mọi đối tượng người dùng.
Tùy chọn Model AI: Cho phép người dùng chọn giữa các mô hình Gemini khác nhau để tối ưu hóa chi phí và hiệu suất.

# Minh họa
Công cụ sẽ biến những hình ảnh chụp màn hình lộn xộn như thế này...

...thành một tệp CSV sạch sẽ, có cấu trúc và sẵn sàng để sử dụng:

Mã số,Tên,Hoạt chất,ĐVT,Tồn kho
CEZ0001,Cezmeta 3g,Diosmectit,Gói,848.00
DAF0003,"Daflon 500mg 450mg; 50mg","Diosmin + hesperidin",Viên,4.00
DIO0009,"Diosrin 450mg; 50mg","Diosmin + hesperidin",Viên,8752.00
DIO0012,Diovan 80 80mg,Valsartan,Viên,0.00
LET0002,"Letdion 5mg/ml x 5ml",Levofloxacin,Lọ,0.00
PHL0004,Phlebodia 600mg,Diosmin,Viên,1926.00
PLE0007,Bukser 600 600mg,Diosmin,Viên,0.00
SME000,Smecta 3g,Diosmectit,Gói,536.00

# Bắt đầu
Để sử dụng công cụ, bạn cần làm theo 3 bước chính: Lấy API Key, Cài đặt & Cấu hình, và Sử dụng.

## Bước 1: Lấy Google API Key (Bắt buộc)
Công cụ cần một "chìa khóa" (API Key) để có thể giao tiếp với trí tuệ nhân tạo của Google. Bạn chỉ cần lấy key này một lần duy nhất.

    1. Truy cập Google AI Studio: Mở trình duyệt web và đi đến địa chỉ: https://aistudio.google.com/app/apikey
    2. Đăng nhập: Đăng nhập bằng tài khoản Google của bạn.
    3. Tạo API Key:
        - Nhấp vào nút Create API key in new project.
        - Một API Key mới sẽ được tạo ra. Nó là một chuỗi ký tự dài.
    4. Sao chép (Copy) API Key: Nhấp vào biểu tượng sao chép bên cạnh chuỗi ký tự để copy key này.

    # QUAN TRỌNG: Hãy coi API Key này như một mật khẩu. Không chia sẻ nó công khai.

## Bước 2: Cài đặt và Cấu hình
    1. Tải xuống: Tải file app.exe (hoặc tên tương tự) từ phần "Releases".
    2. Tạo tệp cấu hình API Key:
        - Trong cùng thư mục chứa file app.exe, tạo một tệp tin mới và đặt tên chính xác là .env.
        - Mở tệp .env bằng Notepad và dán nội dung sau vào, thay YOUR_API_KEY_HERE bằng API Key bạn vừa sao chép ở Bước 1:

        GOOGLE_API_KEY = 'YOUR_API_KEY_HERE'
        - Lưu và đóng tệp.

    Thư mục của bạn bây giờ sẽ trông như thế này:

    /ImageExtractor/
    ├── app_name.exe
    └── .env
## Bước 3: Hướng dẫn sử dụng
Sau khi đã cấu hình xong, hãy chạy file app.exe để mở ứng dụng.

    1. Chọn Thư mục Ảnh:

    - Nhấn vào nút "Browse..." ở mục "1. Select Image Folder".
    - Chọn thư mục chứa tất cả các hình ảnh bạn muốn trích xuất dữ liệu.

    2. Chọn Nơi Lưu File CSV:

    - Nhấn vào nút "Save As..." ở mục "2. Select Output CSV File".
    - Chọn vị trí bạn muốn lưu kết quả và đặt tên cho tệp (ví dụ: ton_kho_thang_9.csv).

    3. Chọn Model AI:

    - Nhấp vào menu thả xuống ở mục "3. Select Model".
    - Chọn model bạn muốn sử dụng. (Các model mới hơn như gemini-3.0-flash có thể được thêm vào trong tương lai).
    - gemini-1.5-flash: Mô hình mới nhất tại thời điểm hiện tại, free.
    - gemini-1.5-flash-latest: Nhanh, chi phí thấp, phù hợp cho hầu hết các trường hợp.
    
    4. Bắt đầu Xử lý:

    - Nhấn vào nút màu xanh "4. Start Processing".
    - Quá trình xử lý sẽ bắt đầu. Bạn có thể theo dõi tiến trình trong ô "Processing Log".
    - Khi hoàn tất, một thông báo thành công sẽ hiện lên và tệp CSV sẽ được lưu tại vị trí bạn đã chọn.

# Mẹo và Xử lý sự cố
- Chất lượng ảnh: Chụp ảnh màn hình rõ nét. Đảm bảo văn bản không bị mờ hoặc nhòe.
- Sẽ luôn có sai sót 5-10% do chất lượng ảnh chụp, cần kiểm tra lại output, thông thường sẽ bị sai ở cột mã số. VD: I -> 1, O -> 0, . . . 
- Lỗi "GOOGLE_API_KEY not found": Đảm bảo bạn đã tạo tệp .env trong cùng thư mục với file .exe và nội dung bên trong là đúng.
- Dữ liệu không chính xác: Nếu kết quả bị sai, hãy thử chụp lại ảnh màn hình rõ hơn hoặc thử đổi sang model AI khác (ví dụ: gemini-1.5-pro-latest).
- Ứng dụng bị chặn: Một số phần mềm diệt virus có thể nhận nhầm app.exe. Nếu ứng dụng không chạy, hãy thử thêm nó vào danh sách ngoại lệ (whitelist) của phần mềm diệt virus.
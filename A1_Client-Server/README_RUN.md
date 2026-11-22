# Hướng dẫn chạy và kiểm thử bản đã sửa

## 1. Môi trường

- Windows PowerShell
- Python 3.14 (hoặc phiên bản tương thích với dependencies của dự án)
- Mở PowerShell tại thư mục `A1_Client-Server`

Nếu đã có `.venv`, kích hoạt:

```powershell
.\.venv\Scripts\Activate.ps1
```

Nếu chưa có môi trường, tạo và cài dependencies:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install cryptography pytest
```

## 2. Chạy ứng dụng (2 terminal)

Terminal 1 — P2 TCP/TLS + UDP relay:

```powershell
python -B -m server.main
```

Terminal 2 — HTTPS Bridge + giao diện:

```powershell
python -B bridge.py --p1-root .
```

Mở trình duyệt tại **https://127.0.0.1:8766/**. Dùng hai cửa sổ hoặc hai profile trình duyệt riêng để đăng nhập Alice và Bob.

## 3. Kiểm thử yêu cầu mới

1. Đăng nhập Alice và Bob.
2. Bob ngắt kết nối; Alice gửi một số tin nhắn riêng cho Bob. Bob đăng nhập lại và kiểm tra toàn bộ tin nhắn đã được nhận.
3. Bob ngắt kết nối; Alice gửi tin nhắn ở Kênh chung. Bob đăng nhập lại và kiểm tra broadcast.
4. Alice chọn file và gửi cho Bob. Bob không cần bấm Chấp nhận; giao diện phải hiển thị tiến độ truyền, sau đó cho phép tải file.
5. Trong khi file đang truyền, Alice gửi tin nhắn riêng hoặc tin nhắn kênh chung. Kiểm tra tin nhắn đến mà tiến trình file vẫn tiếp tục.
6. So sánh kích thước hoặc SHA-256 file tải về với file gốc nếu cần nghiệm thu tính toàn vẹn.

**Lưu ý:** Tin nhắn offline chỉ được lưu trong RAM của P2. Chúng được giữ qua các lần đăng nhập/ngắt kết nối trong cùng một lần chạy Server; khi tắt hoặc khởi động lại P2, hàng đợi RAM bị mất. File vẫn yêu cầu người gửi và người nhận có phiên file đang hoạt động; không hỗ trợ gửi file tới người nhận offline trong bản sửa này.

## 4. Kiểm thử tự động

Chạy nhóm kiểm thử trọng tâm cho các thay đổi:

```powershell
python -m pytest tests/test_message_router.py tests/test_file_bridge.py tests/test_accept_timeout.py tests/test_integrated_edges.py -q
```

Chạy toàn bộ unit test theo cấu hình của nhóm:

```powershell
python -m unittest discover -s tests -v
```

Một số bài kiểm thử được đánh dấu `large` hoặc `load` là kiểm thử mở rộng, có thể cần thời gian và tài nguyên lớn hơn.

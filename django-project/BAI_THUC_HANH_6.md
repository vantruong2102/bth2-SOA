# Bài thực hành 6: Kết nối quy trình bán hàng

## Khởi động dịch vụ


```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
$env:DJANGO_SERVICE = "auth"
.\venv\Scripts\python.exe manage.py runserver 8000
# Terminal thu hai:
$env:DJANGO_SERVICE = "product"
.\venv\Scripts\python.exe manage.py runserver 8001
# Terminal thu ba:
$env:DJANGO_SERVICE = "order"
.\venv\Scripts\python.exe manage.py runserver 8002
# Terminal thu tu:
$env:DJANGO_SERVICE = "report"
.\venv\Scripts\python.exe manage.py runserver 8003
```

Mỗi lệnh chạy ở terminal riêng. Cấu hình PostgreSQL trong `myproject/settings.py` phải trỏ tới bốn database tương ứng và các migration cần được áp dụng trước khi chạy.

## Gọi API theo quy trình

Mọi request dưới đây dùng header `Authorization: Bearer <token>` và `Content-Type: application/json`. Lấy token bằng `POST http://localhost:8000/` với `{"userName":"...","password":"..."}`.

1. Xem sản phẩm và tồn kho: `GET http://localhost:8001/products/`.
2. Tạo đơn chờ: `POST http://localhost:8002/orders/` với `{"customer_name":"Nguyen An","customer_email":"an@example.com"}`. Response trả về `id` đơn hàng.
3. Thêm từng sản phẩm: `POST http://localhost:8002/order_items/` với `{"order":1,"product_id":1,"quantity":2}`. Dùng ID đơn vừa nhận. API lấy giá hiện tại từ Product Service, lưu giá tại thời điểm đặt và tự trừ tồn kho qua `PUT /products/:id/`. Không gọi thêm PUT trừ kho lần nữa.
4. Xác nhận thanh toán/vận chuyển giả lập: `PUT http://localhost:8002/orders/1/` với `{"status":"completed"}`.
5. Tạo báo cáo đơn hàng và báo cáo sản phẩm: `POST http://localhost:8003/reports/orders/` với `{"order_id":1,"unit_costs":{"1":"12.50","2":"7.00"}}`. Gửi giá vốn theo từng product ID; dịch vụ lấy số lượng và giá bán từ đơn đã hoàn tất rồi tạo báo cáo tổng cùng các báo cáo sản phẩm.
6. Tra cứu: `GET /reports/orders/`, `GET /reports/orders/:id/`, `GET /reports/products/`, `GET /reports/products/:id/` trên cổng `8003`.

Ví dụ các bước 3–5 dùng chung `order=1`/`order_id=1` và product ID đã có trong Product Service. Giá vốn là dữ liệu nhập cho bài báo cáo; `revenue` được tính từ `unit_price × quantity`, còn `cost` từ `unit_cost × quantity`.

## Kiểm tra lỗi nghiệp vụ

- Thiếu/sai JWT: `401 Unauthorized`.
- Product ID không tồn tại hoặc số lượng vượt tồn kho: request thêm item bị từ chối, đơn và tồn kho không đổi.
- Tạo báo cáo trước khi đơn `completed`, thiếu giá vốn hoặc gửi đơn không có sản phẩm: request bị từ chối với `400 Bad Request`.
- Nếu Order Service không ghi được item sau khi cập nhật kho, dịch vụ thử hoàn lại tồn kho và trả lỗi `500`.

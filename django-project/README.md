# Bài tập SOA: REST API bằng Django

Repository triển khai bài thực hành 1–6 bằng Django REST Framework. Các service được tách theo Django app và chạy riêng trên các cổng 8000–8003.

## Folder theo bài thực hành

| Bài | Folder / file | Nội dung |
| --- | --- | --- |
| 1 | `./`, `hello/` | Khởi tạo môi trường Django và API Hello World; không có app riêng cho bài này. |
| 2 | `hello/` | Đăng nhập, JWT, xác thực token và middleware. |
| 3 | `products/` | Product Service: CRUD sản phẩm và tồn kho. |
| 4 | `orders/` | Order Service: đơn hàng, chi tiết đơn và tích hợp tồn kho. |
| 5 | `reports/` | Reporting Service: báo cáo theo đơn hàng/sản phẩm, doanh thu, chi phí và lợi nhuận. |
| 6 | `BAI_THUC_HANH_6.md` | Hướng dẫn nối quy trình mua hàng và gọi API demo; mã tích hợp nằm trong `orders/` và `reports/`. |

## Tài khoản demo

```text
Username: admin123
Password: 12345
```

Đăng nhập bằng `POST http://localhost:8000/` với body JSON:

```json
{"userName":"admin123","password":"12345"}
```

Gửi token nhận được trong header `Authorization: Bearer <token>` cho các API cần xác thực.

## Service và cổng

| Service | `DJANGO_SERVICE` | Cổng | API chính |
| --- | --- | ---: | --- |
| Auth | `auth` | 8000 | `/`, `/auth/`, `/hello/` |
| Product | `product` | 8001 | `/products/` |
| Order | `order` | 8002 | `/orders/`, `/order_items/` |
| Reports | `report` | 8003 | `/reports/orders/`, `/reports/products/` |

Xem [hướng dẫn Bài thực hành 6](BAI_THUC_HANH_6.md) để biết các request trong quy trình mua hàng. Cấu hình database và cách chạy service được ghi trong `myproject/settings.py` và tài liệu Bài 6.

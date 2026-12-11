# TK-2 · Hộp ma (E6) trên tán cây và hàng rào ven đường ở ngưỡng score thấp

- **Mã:** TK-2
- **Batch:** lo3, lo4, lo5, lo6
- **Mức:** chinh (đáng kể)
- **Trạng thái:** mở
- **Kiểu:** E6
- **Hiện tượng:** Khi mở kiểm định trực tiếp bằng ảnh camera trên CVAT ở Vòng 2, `4/15` hộp kiểm tra trên các lô PointPillars (`26,7%`) không phải phương tiện thật mà là tán cây hoặc hàng rào ven đường bị gán nhãn `Car` hoặc `Cyclist`.
- **Bằng chứng:** `ket-qua/audit_log.csv` các dòng `lo3 s03f45:p3`, `lo4 s04f07:p2`, `lo5 s01f40:p19`, `lo6 s03f57:p23` — quan sát trực tiếp trên ảnh camera CVAT xác nhận tại tọa độ hộp chỉ có thân cây/tán cây hoặc dải hàng rào, không có người đi xe hay ô tô.
- **Ví dụ:** `lo3 s03f45:p3` (`pp_id=957`, `Cyclist`, `sc = 0,27`, thực tế là cây), `lo4 s04f07:p2` (`pp_id=698`, `Car`, thực tế là hàng rào), `lo5 s01f40:p19` (`pp_id=529`, `Car`, thực tế là cây), `lo6 s03f57:p23` (`pp_id=152`, `Cyclist`, thực tế là cây).
- **Tác động:** Làm tăng tỉ lệ dương tính giả (false positive), gây tốn công xóa hộp ma (`0,3` công/box như đo ở T1: xóa `4/13` hộp trên `s04f52`) và có thể đánh lừa các quy tắc thống kê tự động khi gộp lẫn hộp ma với vật thật.
- **Đề nghị:** Nâng ngưỡng lọc `score` mặc định cho `Cyclist` (`≥ 0,40`) và huấn luyện bổ sung mẫu âm khó (hard negative mining) cho thân cây, cột đèn, hàng rào ven đường; kết hợp kiểm tra hợp nhất LiDAR–camera nếu có calibration.
- **Đã làm:** Ghi nhận đầy đủ vào `audit_log.csv` và `model_defect_report.md`; không xóa lẻ để bảo toàn tính nhất quán cho phép biến đổi cả lô, đề nghị đội model xử lý ở ngưỡng xuất pre-label.

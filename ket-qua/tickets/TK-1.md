# TK-1 · PointPillars sinh hộp ma Car đè ngay vị trí xe thu dữ liệu (ego vehicle, r < 2 m)

- **Mã:** TK-1
- **Batch:** lo1, lo3, lo4, lo5, lo6 *(lặp trên toàn bộ 5 lô PointPillars)*
- **Mức:** chinh (đáng kể)
- **Trạng thái:** mở
- **Kiểu:** E6
- **Hiện tượng:** Model PointPillars dự đoán `30` hộp ma `Car` có tâm nằm trong bán kính `r < 2,0 m` quanh gốc LiDAR (đè trực tiếp lên thân xe thu dữ liệu) trên `30` frame của 5 lô (`lo1`: 6, `lo3`: 7, `lo4`: 5, `lo5`: 5, `lo6`: 7; điểm tin cậy `pp_score = 0,34–0,51` hoặc để trống).
- **Bằng chứng:** Thống kê toàn lô từ `src/batch_checks.py` (`r = hypot(x, y) < 2,0 m`); trùng khớp lỗi đã ghi nhận ở Day 24 (`ket-qua/prelabel_report.md`: `s04f52:p13`, `r = 1,1 m`, `sc = 0,41`, hộp ma phải xóa).
- **Ví dụ:** `lo1 s01f59:p40` (`r = 0,42 m`), `lo3 s01f33:p14` (`r = 0,90 m`, `sc = 0,34`), `lo4 s02f27:p12` (`r = 0,28 m`), `lo5 s02f33:p17` (`r = 0,42 m`, `sc = 0,42`), `lo6 s05f41:p23` (`r = 0,29 m`).
- **Tác động:** `30` box `Car` giả nằm ngay trung tâm cảm biến trên gần như mọi frame; nếu Release mà đội hậu xử lý/lọc không gỡ hoặc không lọc vùng ego khi huấn luyện, model thế hệ sau sẽ học nhận nhầm điểm phản xạ từ nóc xe chủ thành `Car`.
- **Đề nghị:** Đội model bổ sung bước lọc hậu xử lý (ego-mask) loại bỏ mọi điểm LiDAR và dự đoán trong hộp bao thân xe chủ (`|x| < 2,5 m, |y| < 1,2 m`) trước khi xuất pre-label.
- **Đã làm:** Không tự ý xóa tay trong `lo<n>_fixed.json` vì đây là lỗi chung của model trên mọi lô PointPillars (để giữ nguyên quy tắc chỉ sửa lỗi cả lô bằng biến đổi hình học và báo về đội model xử lý triệt để).

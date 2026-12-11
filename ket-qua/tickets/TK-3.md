# TK-3 · PointPillars có 0% recall trên lớp Truck và Bus ở toàn bộ 5 lô model

- **Mã:** TK-3
- **Batch:** lo1, lo3, lo4, lo5, lo6
- **Mức:** nang (nặng)
- **Trạng thái:** mở
- **Kiểu:** E5
- **Hiện tượng:** Toàn bộ 5 lô chạy model PointPillars (`947` hộp trong `≤ 50 m`, tổng `30` frame) có **`0` hộp `Truck` và `0` hộp `Bus`**, trong khi lô đối chiếu `lo2` (`6` frame) có `8` `Truck` và `2` `Bus` trong `≤ 50 m` (`11 Truck, 4 Bus` toàn bộ).
- **Bằng chứng:** Thống kê từ `check_setup.py --data data --counts` và bảng `src/batch_checks.py`; đối chiếu trực tiếp với Day 24 (`gold_report.md`: PointPillars `r0 = 334` hộp có `0/334` `Truck` và `0/334` `Bus`, buộc người gán phải thêm thủ công `Bus` và đổi nhãn `Car → Truck`).
- **Ví dụ:** `lo1` (`0 Truck, 0 Bus / 220 box`), `lo3` (`0 / 183`), `lo4` (`0 / 170`), `lo5` (`0 / 182`), `lo6` (`0 / 192`) so với `lo2` (`11 Truck, 4 Bus / 145 box`).
- **Tác động:** Mọi xe tải và xe buýt trong 5 lô đều bị bỏ sót (`E5`, tốn `1,0` công/box để vẽ mới) hoặc bị gán nhầm sang `Car` (`E4`), gây rủi ro an toàn cao với phương tiện kích thước lớn nếu dùng thẳng pre-label.
- **Đề nghị:** Kiểm tra lại cấu hình lớp đầu ra (class mapping / anchor sizes cho `Truck` và `Bus`) của bản PointPillars đang triển khai (có khả năng bản trọng số KITTI 3 lớp `Car/Cyclist/Pedestrian` chưa được map hoặc fine-tune thêm `Truck/Bus` trên dữ liệu VF).
- **Đã làm:** Giữ nguyên các lớp hiện có khi sửa lỗi hình học cả lô ở `lo1, lo3, lo4, lo6`; báo cáo rõ hạn chế 0% recall `Truck/Bus` lên đội model.

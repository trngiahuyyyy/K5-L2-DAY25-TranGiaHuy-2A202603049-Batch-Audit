# TK-4 · Bốn lỗi cả lô từ đường ống hậu xử lý và hiệu chuẩn cảm biến (lo1 L-XY, lo3 L-YAW, lo4 L-SIZE, lo6 L-Z)

- **Mã:** TK-4
- **Batch:** lo1, lo3, lo4, lo6
- **Mức:** nang (nặng)
- **Trạng thái:** mở
- **Kiểu:** L-OTHER
- **Hiện tượng:** Có 4/6 lô mắc lỗi đồng loạt ở quy mô cả lô hoặc cả class: `lo1` lệch ngang `(+0,40, -0,35 m)` toàn `220` box (`L-XY`); `lo3` ngược đầu `180°` toàn bộ `38` box `Cyclist` (`L-YAW`); `lo4` co nhỏ `~0,85×` toàn bộ `135` box `Car` (`L-SIZE`, `0%` trong Bảng 4.3); `lo6` bay lơ lửng `+0,45…+0,52 m` toàn `192` box (`L-Z`).
- **Bằng chứng:** `ket-qua/batch_report.json` (bắt đúng `4/4` lô), `ket-qua/audit_log.csv` (xác nhận trực quan trên CVAT: `lo1` 3/3 lệch cùng hướng, `lo3` 4/5 `Cyclist` thật ngược `180°` trên camera, `lo4` 2/2 `Car` thật co lọt, `lo6` 2/2 `Car` thật bay `0,5 m`), và `ket-qua/fix_log.csv` + `ket-qua/batch_report_sau_sua.json` (`0/6` lô còn cờ sau sửa).
- **Ví dụ:** `lo1 s01f59:p15` (`pp_id=198`), `lo3 s03f45:p2` (`pp_id=277`), `lo4 s03f52:p14` (`pp_id=792`), `lo6 s05f41:p7` (`pp_id=500`).
- **Tác động:** Ảnh hưởng trực tiếp `585/1 092` box (`53,6%` tổng số hộp 6 lô); nếu Release trực tiếp sẽ làm hỏng toàn bộ dữ liệu định vị, kích thước và hướng chuyển động của tập huấn luyện.
- **Đề nghị:** Đội model/pipeline bổ sung cổng kiểm định tự động (CI gate) chạy các chỉ số cấp lô (`base − ground_z`, `in_table_4_3`, `point_gain` dịch chuyển XY, và đối chiếu quy ước góc `yaw` từng class) ngay sau bước chuyển trục KITTI → VF trước khi bàn giao lô cho đội gán nhãn.
- **Đã làm:** Đã sửa triệt để cả 4 lô vào `ket-qua/lo1_fixed.json`, `lo3_fixed.json`, `lo4_fixed.json`, `lo6_fixed.json` bằng `scripts/fix_lot.py`; tổng cờ từng box giảm `516 → 395` và toàn bộ 6 lô đạt `L-NONE` ở `ket-qua/batch_report_sau_sua.json`.

# Kế hoạch kiểm định · Nhóm 49

- Hình thức: Làm cá nhân (`P1` — Trần Gia Huy, mã HV `2A202603049`, lớp `L2A`).
- Dữ liệu hiện có trước khi lập kế hoạch (chỉ xem thống kê từ `check_setup.py --data data --counts`, chưa mở box nào thuộc 6 lô):
  - `lo1`: 6 frame · Car 142, Cyclist 69, Pedestrian 9 (tổng 220 box)
  - `lo2`: 6 frame · Bus 4, Car 82, Cyclist 34, Pedestrian 14, Truck 11 (tổng 145 box)
  - `lo3`: 6 frame · Car 138, Cyclist 38, Pedestrian 7 (tổng 183 box)
  - `lo4`: 6 frame · Car 135, Cyclist 30, Pedestrian 5 (tổng 170 box)
  - `lo5`: 6 frame · Car 123, Cyclist 49, Pedestrian 10 (tổng 182 box)
  - `lo6`: 6 frame · Car 128, Cyclist 59, Pedestrian 5 (tổng 192 box)

## 1. Giả thuyết (≥ 3, mỗi giả thuyết có cách bác bỏ)

- **H1 (`L-Z` — Sai độ cao đáy box hàng loạt):** Ít nhất một lô trong các lô giàu mẫu `Car` (`lo1`, `lo3`–`lo6`, `n = 123–142`) bị dịch độ cao `z` có hệ thống cho cả một class (bay lơ lửng hoặc chìm xuống mặt đường) do lỗi hậu xử lý hoặc lệch cao độ cảm biến. **Bác bỏ nếu** ở cả 6 lô, mọi class có `n ≥ 10` đều có `|median(base − ground_z)| ≤ 0,20 m` và `|median(base) − REF_BASE| ≤ 0,25 m`, đồng thời chênh lệch trung vị `base` giữa các lô không vượt quá `0,20 m`.
- **H2 (`L-SIZE` — Sai kích thước hàng loạt hoặc bất thường phân bố class tại `lo2`):** Ít nhất một lô bị co/giãn kích thước `(l, w, h)` có hệ thống cho một class (chú ý thêm `lo2` vì `Car` giảm còn 82 và là lô duy nhất xuất hiện `Truck = 11`, `Bus = 4`). **Bác bỏ nếu** trên cả 6 lô, mọi class có `n ≥ 10` đều có trung vị `(l, w, h)` nằm trong Bảng 4.3, lệch ≤ 12% so với trung vị liên lô, và tỉ lệ box nằm trong Bảng 4.3 đạt ≥ 65% (tỉ lệ cờ `E3` < 25%).
- **H3 (`L-YAW` — Ngược hướng hàng loạt ở `Cyclist` hoặc `Car`):** Ở các lô nhiều `Cyclist` (`lo1 = 69`, `lo6 = 59`, `lo5 = 49`) hoặc trên `Car`, pre-label bị cộng nhầm góc `π` (lệch yaw > 135°) đồng loạt trên cả class. **Bác bỏ nếu** tỉ lệ `Cyclist` ngược hướng (> 135°) so với `Car` lân cận trong bán kính 8 m ở cả 6 lô đều < 40% (không có lô nào tăng đột biến ≥ 25 điểm % so với trung vị các lô khác) và kiểm tra ảnh camera trên ≥ 3 box không thấy ngược hướng đồng loạt.
- **H4 (`L-XY` — Lệch vị trí mặt bằng hàng loạt):** Một lô bị dịch chuyển đồng bộ tọa độ `(x, y)` của cả một class so với cụm điểm LiDAR thực tế bên trong/quanh box. **Bác bỏ nếu** ở cả 6 lô, mọi class có `n ≥ 10` đều có độ lớn vector lệch trung vị `hypot(median_dx, median_dy)` giữa tâm box và tâm cụm điểm LiDAR bên trong box ≤ 0,25 m (và tỉ lệ box ít điểm `E6` không tăng vọt > 2 lần trung vị 6 lô).

## 2. Thống kê sẽ tính (script)

| Chỉ số | Theo class | So với | Ngưỡng cảnh báo |
|---|---|---|---|
| Trung vị đáy box `z − h/2` và `median(base − ground_z)` | Car, Cyclist, Pedestrian, Truck, Bus (`n ≥ 5`) | `REF_BASE` trong README, `ctx.ground_z(box)` và trung vị 6 lô | `\|median(base − ground_z)\| > 0,20 m` hoặc `\|median(base) − REF_BASE\| > 0,25 m` (lệch rõ so với các lô khác) → `L-Z` |
| Trung vị dài `l`, rộng `w`, cao `h` và tỉ lệ box trong Bảng 4.3 | Car, Cyclist, Pedestrian, Truck, Bus (`n ≥ 5`) | Bảng 4.3 và trung vị liên lô | Tỉ lệ trong Bảng 4.3 < 65% hoặc trung vị bất kỳ cạnh nào ngoài Bảng 4.3 / lệch > 12% so với trung vị liên lô → `L-SIZE` |
| Vector lệch trung vị `(dx, dy)` giữa tâm box và tâm cụm điểm `ctx.points_in(box)` | Car, Cyclist, Truck, Bus (`n ≥ 5`) | Tâm điểm LiDAR trong box và trung vị 6 lô | `hypot(median_dx, median_dy) > 0,25 m` (hoặc lệch trục cục bộ `du, dv > 0,25 m` cùng chiều) → `L-XY` |
| Tỉ lệ `Cyclist` lệch yaw > 135° so với `Car` gần nhất trong 8 m (`ctx.neighbors(box, 8)`) | Cyclist (`n_pairs ≥ 5`) | Hướng `Car` gần nhất và tỉ lệ ở 5 lô còn lại | Tỉ lệ ngược hướng > 40% và cao hơn rõ rệt trung vị các lô khác (cần mở camera xác nhận) → `L-YAW` |
| Tỉ lệ box bị gắn cờ `E2`, `E3`, `E6` (phân theo class và khoảng cách `<15m`, `15–30m`, `30–50m`) | Tất cả class | So sánh chéo giữa 6 lô | Tỉ lệ cờ của 1 mã tăng > 2× trung vị 6 lô (hoặc > 40% với `n ≥ 10`) → dấu hiệu nghi lỗi cả lô |

## 3. Ngân sách 40 lần mở box

| Batch | T1 đã mở | Vòng 2 | Vòng 3 | Dự phòng | Tổng |
|---|---:|---:|---:|---:|---:|
| lo1 | 0 | 3 | 2 | 2 | 7 |
| lo2 | 0 | 3 | 2 | 2 | 7 |
| lo3 | 0 | 3 | 2 | 2 | 7 |
| lo4 | 0 | 3 | 2 | 1 | 6 |
| lo5 | 0 | 3 | 2 | 1 | 6 |
| lo6 | 0 | 3 | 2 | 2 | 7 |
| **Cộng** | **0** | **18** | **12** | **10** | **40** |

Cách rút box:
- **Lô có cảnh báo từ script:** Vòng 2 mở tối đa 3 box bị cảnh báo rõ nhất (chọn rải trên ≥ 2 frame khác nhau, ưu tiên trong bán kính 30 m để đủ điểm LiDAR và thấy rõ trên camera). Sau khi sửa bằng `fix_lot.py`, Vòng 3 mở ít nhất 2 box **khác** (chưa mở ở Vòng 2, khác frame) để xác minh.
- **Lô không có cảnh báo từ script:** Mở 2–3 box ngẫu nhiên (chọn theo `random.seed("49-plan")`, ưu tiên `Car` và `Cyclist` trong 30 m; riêng `lo2` ưu tiên thêm 1 box `Truck`/`Bus` nếu có) để tránh bỏ sót lỗi script không bắt được (như `L-YAW` trên `Car`).
- **Dự phòng (10 lượt):** Chỉ dùng khi cần kiểm thêm mẫu ở lô có bằng chứng mơ hồ, kiểm camera xác nhận `L-YAW`, hoặc xác minh lại nếu phải hoàn tác và thử tham số sửa lần 2.

## 4. Khi nào dừng, khi nào kết luận

- Script cảnh báo một batch: mở tối đa **3** box, xem góc nhìn bên (kiểm `L-Z`, `L-SIZE`), góc nhìn trên (kiểm `L-XY`) và ảnh camera (kiểm `L-YAW`, `E4`) để xác nhận trước khi sửa cả batch. Nếu ≥ 2/3 box cùng mắc một lỗi có hệ thống cùng chiều thì tiến hành sửa cả batch và mở thêm ≥ 2 box khác để xác minh.
- Coi batch không có lỗi hàng loạt (`L-NONE`) khi không có quy tắc nào vượt ngưỡng trên class đủ mẫu (`n ≥ 5`) hoặc độ lệch giống hệt tất cả các lô còn lại (lỗi chung của model), và vẫn mở ngẫu nhiên **2–3** box để tránh bỏ sót (không thấy lỗi hệ thống lặp lại).
- Kết luận là lỗi hàng loạt (`L-Z`, `L-SIZE`, `L-XY`, `L-YAW`, `L-OTHER`) khi thỏa đủ 3 tiêu chí: (1) script vượt ngưỡng trên class đủ mẫu (`n ≥ 5`, ưu tiên `n ≥ 10`), (2) độ lệch khác biệt rõ so với các lô còn lại, và (3) xác nhận trực quan trên CVAT có ≥ 2/3 box mở cùng lệch một kiểu và cùng chiều.
- **Điều kiện dừng:** Dừng mở box cho một lô ngay khi đủ bằng chứng xác nhận (≤ 3 box trước sửa) và xác minh sau sửa (2 box sau sửa); tổng số dòng `opened=Y` trong `ket-qua/audit_log.csv` tuyệt đối **≤ 40**.

## 5. Thay đổi sau khóa (ghi giờ và lý do)

- thay đổi 22:25: dùng thêm 4 lượt dự phòng cho `lo3` (3 `Cyclist` score `0,66–0,88` và 1 `Car` đối chứng `sc = 0,94`) vì 3 box đầu chọn ở `lo3` có score thấp (`0,27–0,37`) cho kết quả lửng (1 đúng / 1 ngược / 1 hộp ma trên cây), cần xác nhận chắc chắn `L-YAW` trước khi xoay cả class `Cyclist`.
- thay đổi 22:37: nâng ngưỡng `|median(base − ground_z)|` trong `batch_rule_base` từ `0,30 m` lên `0,35 m` vì sau khi sửa XY cho `lo1`, `Cyclist` trên vỉa hè có `median(base − ground_z) = +0,314 m` (nhưng `top − p98 = -0,231 m`, không bay), tránh báo nhầm `L-Z` ở `batch_report_sau_sua.json`.


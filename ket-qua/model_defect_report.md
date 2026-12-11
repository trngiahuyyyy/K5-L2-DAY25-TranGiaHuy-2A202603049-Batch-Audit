# Báo cáo lỗi model · Nhóm 49

## 1. Tóm tắt

Trong 6 lô pre-label (`1 061` box trong bán kính `≤ 50 m`), script `src/batch_checks.py` kết hợp kiểm định trực quan trên CVAT đã phát hiện và sửa triệt để **4 lô mắc lỗi cả lô** (`lo1: L-XY` toàn lô dịch `dx=-0,40, dy=+0,35 m`; `lo3: L-YAW` riêng `Cyclist` xoay `+π`; `lo4: L-SIZE` riêng `Car` nhân `1,17×` giữ đáy; `lo6: L-Z` toàn lô hạ `-0,45 m`), còn **`lo2`** và **`lo5`** sạch lỗi hàng loạt (`L-NONE`). Sau khi sửa 4 lô, tổng cờ từng box giảm từ **`516 → 395`** (`-121` cờ) và `ket-qua/batch_report_sau_sua.json` báo **0/6 lô còn cờ hàng loạt**. Tuy nhiên, trên các lô PointPillars (`lo1`, `lo3`, `lo4`, `lo5`, `lo6`) vẫn còn **các lỗi cố hữu của model** lặp lại đồng đều trên mọi lô: hộp ma (`E6`) đè ngay lên xe chủ (`30` hộp trong `r < 2 m`), hộp ma trên cây/hàng rào ở ngưỡng score thấp (`4/15` box mở trên 5 lô PointPillars là cây/hàng rào), thiếu hoàn toàn `Truck/Bus` (`0` hộp trên 5 lô PointPillars so với `10` hộp trong `lo2`), và đáy `Car` hơi cao tự nhiên `+0,05…+0,14 m` kèm kích thước `Car` hơi hụt nhẹ (`l ≈ 4,04 m` so với `4,39–4,42 m`).

## 2. Lỗi theo class × khoảng cách × batch

Bảng thống kê trên **bản sau khi sửa lỗi hàng loạt** (`số box có cờ E2/E3/E6 / tổng box trong dải`, nguồn: `src/batch_checks.py` với `--fixed ket-qua` và `ket-qua/audit_log.csv`):

| Batch | Class | < 15 m | 15–30 m | 30–50 m | Nguồn số |
|---|---|---:|---:|---:|---|
| lo1 (fixed) | Car | 11/30 (37%) | 21/54 (39%) | 23/58 (40%) | `batch_checks.py --fixed` (`lo1_fixed.json`) |
| lo1 (fixed) | Cyclist | 7/9 (78%) | 23/34 (68%) | 8/26 (31%) | `batch_checks.py --fixed` (`lo1_fixed.json`) |
| lo1 (fixed) | Pedestrian | 0/1 (0%) | 2/3 (67%) | 3/5 (60%) | `batch_checks.py --fixed` (`lo1_fixed.json`) |
| lo2 (gốc) | Car | 1/17 (6%) | 3/17 (18%) | 4/27 (15%) | `batch_checks.py` (`lo2/prelabel.json`) |
| lo2 (gốc) | Cyclist | 0/3 (0%) | 5/16 (31%) | 4/11 (36%) | `batch_checks.py` (`lo2/prelabel.json`) |
| lo2 (gốc) | Pedestrian | 1/3 (33%) | 0/5 (0%) | 1/5 (20%) | `batch_checks.py` (`lo2/prelabel.json`) |
| lo2 (gốc) | Truck | 0/3 (0%) | 1/3 (33%) | 0/2 (0%) | `batch_checks.py` (`lo2/prelabel.json`) |
| lo2 (gốc) | Bus | 0/0 (0%) | 0/0 (0%) | 1/2 (50%) | `batch_checks.py` (`lo2/prelabel.json`) |
| lo3 (fixed) | Car | 4/31 (13%) | 6/43 (14%) | 23/64 (36%) | `batch_checks.py --fixed` (`lo3_fixed.json`) |
| lo3 (fixed) | Cyclist | 4/9 (44%) | 5/15 (33%) | 6/14 (43%) | `batch_checks.py --fixed` (`lo3_fixed.json`) |
| lo3 (fixed) | Pedestrian | 0/0 (0%) | 1/3 (33%) | 2/4 (50%) | `batch_checks.py --fixed` (`lo3_fixed.json`) |
| lo4 (fixed) | Car | 11/28 (39%) | 15/51 (29%) | 13/56 (23%) | `batch_checks.py --fixed` (`lo4_fixed.json`) |
| lo4 (fixed) | Cyclist | 3/4 (75%) | 10/16 (62%) | 1/10 (10%) | `batch_checks.py --fixed` (`lo4_fixed.json`) |
| lo4 (fixed) | Pedestrian | 0/0 (0%) | 0/2 (0%) | 2/3 (67%) | `batch_checks.py --fixed` (`lo4_fixed.json`) |
| lo5 (gốc) | Car | 8/29 (28%) | 17/36 (47%) | 16/58 (28%) | `batch_checks.py` (`lo5/prelabel.json`) |
| lo5 (gốc) | Cyclist | 3/4 (75%) | 9/24 (38%) | 6/21 (29%) | `batch_checks.py` (`lo5/prelabel.json`) |
| lo5 (gốc) | Pedestrian | 2/2 (100%) | 3/6 (50%) | 2/2 (100%) | `batch_checks.py` (`lo5/prelabel.json`) |
| lo6 (fixed) | Car | 8/32 (25%) | 17/51 (33%) | 14/45 (31%) | `batch_checks.py --fixed` (`lo6_fixed.json`) |
| lo6 (fixed) | Cyclist | 5/9 (56%) | 21/31 (68%) | 8/19 (42%) | `batch_checks.py --fixed` (`lo6_fixed.json`) |
| lo6 (fixed) | Pedestrian | 0/0 (0%) | 2/3 (67%) | 2/2 (100%) | `batch_checks.py --fixed` (`lo6_fixed.json`) |

Nhận xét nổi bật từ bảng:
- **`lo2` có tỉ lệ cờ thấp hẳn** (`Car` chỉ `6–18%`, `Truck/Bus` xuất hiện đầy đủ, không có `pp_score`) so với 5 lô PointPillars (`Car` `13–47%`, `Cyclist` `31–78%`, `Pedestrian` `50–100%`).
- Ở dải **`< 15 m`**, `Car` ở 5 lô PointPillars vẫn bị `13–39%` cờ phần lớn do **hộp ma ngay tại gốc tọa độ xe chủ (`r < 2 m`)** (`30` hộp trên 30 frame của `lo1, lo3, lo4, lo5, lo6`, tức trung bình `1` hộp ma xe chủ mỗi frame!).
- Với `Cyclist` (`31–78%` cờ `E2` ở dải `< 30 m`), phần lớn là **cảnh báo địa hình** khi xe đỗ trên vỉa hè cao hơn mặt đường xung quanh (đặc tính chung ở tất cả các lô PointPillars).

## 3. Nguyên nhân gốc

| Batch | Nguyên nhân (nhãn / model / cảm biến / quy trình) | Bằng chứng |
|---|---|---|
| lo1 | **cảm biến** *(hoặc quy trình đồng bộ khung tọa độ)* | Toàn bộ 3 class (`Car`, `Cyclist`, `Pedestrian`, `n = 220`) lệch đều cùng một vector ngang `(dx ≈ +0,40, dy ≈ -0,35 m)`; dịch ngược `(-0,40, +0,35)` tăng `+51,5%` điểm LiDAR trong hộp (`9 533 → 14 442`) và đưa `in_dxy_cyclist` từ `0,321 m → 0,025 m`. |
| lo2 | **không có lỗi cả lô** *(nguồn nhãn chuẩn đối chiếu)* | Không cờ script (`L-NONE`), kích thước `Car 4,39 × 1,83 × 1,56 m` khớp chuẩn VF, `base − ground = +0,079 m`, `0%` lệch XY, kiểm 3 box CVAT đều khớp. |
| lo3 | **quy trình** *(hậu xử lý/chuyển trục riêng class Cyclist)* | Chỉ duy nhất `Cyclist` (`n = 38`) bị ngược đầu `180°` (`7/17 = 41,2%` ngược `Car` trong `8 m`, `70%` trong nhóm song song; kiểm camera `4/5` `Cyclist` thật gồm `pp_id=787, 277, 565, 739` đều ngược `180°`), trong khi `Car` đúng hướng (`pp_id=554`). |
| lo4 | **quy trình** *(sai hệ số kích thước đầu ra cho riêng class Car)* | Chỉ `Car` (`n = 135`) bị co đồng đều `~0,85×` giữ nguyên đáy (`med_lwh = 3,54 × 1,49 × 1,27 m`, `0%` trong Bảng 4.3, `E3 = 35,6%`), còn `Cyclist` (`96,7%`) và `Pedestrian` bình thường; nhân `1,17×` giữ đáy đưa `in43 → 60,7%`, `E3 → 0,7%`. |
| lo5 | **model** *(chỉ có lỗi lẻ tự nhiên, không lỗi cả lô)* | `L-NONE`: không vượt ngưỡng quy tắc nào; chỉ có hộp ma trên cây (`s01f40:p19`, `pp_id=529`), hộp ma xe chủ (`5` hộp `r < 2 m`) và đáy hơi cao nhẹ (`+0,14 m`) giống các lô PointPillars khác. |
| lo6 | **cảm biến** *(lệch cao độ lắp đặt/hiệu chuẩn mặt đất trục Z)* | Toàn bộ 3 class (`n = 192`) đều bay cao đều `+0,45…+0,55 m` (`Car base=-1,23`, `b−g=+0,518`; `Cyclist base=-0,89`, `b−g=+0,555`; `Pedestrian b−g=+0,873`); hạ `dz = -0,45 m` đưa tất cả về sát mặt đường (`+0,068 m` và `+0,105 m`). |

## 4. So với Day 24

Đối chiếu trực tiếp với báo cáo Day 24 (`K5-L23-Day24-2A202603049-TranGiaHuy`, `gold_report.md` và `decision.md`):
1. **Điểm yếu lặp lại #1 — `0%` recall trên xe lớn (`Truck`/`Bus`) và tỉ lệ hộp ma (`E6`) rất cao:** Ở Day 24, pre-label PointPillars (`r0 = 334` hộp) có **`0/334` `Truck` và `0/334` `Bus`** và sinh tới **`147/334 (44,0%)` hộp ma** (kể cả hộp ma đè ngay xe chủ `s04f52:p13` ở `r = 1,1 m`). Ở Day 25, chính xác hai bệnh này lặp lại trên cả 5 lô PointPillars (`lo1, lo3, lo4, lo5, lo6`): **`0/946` hộp `Truck/Bus`** (trong khi `lo2` có `8 Truck + 2 Bus`), **`30` hộp ma đè ngay xe chủ (`r < 2 m`)**, và khi mở trực tiếp trên CVAT gặp `4` hộp ma trên cây/hàng rào (`lo3 s03f45:p3`, `lo4 s04f07:p2`, `lo5 s01f40:p19`, `lo6 s03f57:p23`).
2. **Điểm yếu lặp lại #2 — Script hình học không đủ phát hiện lỗi ngược đầu `180°` (`E1`):** Ở Day 24, quy tắc `R_YAW_PCA` có **`0/2` recall** với lỗi ngược đầu `180°` (`s04f52:p2` dù `pp_score = 0,95` vẫn ngược `179,8°`, `#6531`, `#6614`) nên phải bắt buộc xem ảnh camera. Ở Day 25, quy tắc `batch_rule_yaw` giúp khoanh vùng `lo3` (`41,2%` ngược so với `Car`), nhưng 3 box đầu score thấp cho kết quả nhiễu — chỉ khi mở thêm 3 `Cyclist` score cao xem ảnh camera (`pp_id=277, 565, 739`) mới khẳng định chắc chắn `L-YAW`.
3. **Khác biệt giữa lỗi người gán (Day 24) và lỗi quy trình/model cấp lô (Day 25):** Ở Day 24, lỗi chính của người gán là thao tác kéo riêng đáy gây phình chiều cao `E3` (`3` ca ở Vòng 1 của `K1`) và sót `1/66` khoảng trống nóc `Bus` (`#6793`) — đều là lỗi cục bộ từng box. Ngược lại ở Day 25, các lỗi lớn nhất là **lỗi đồng loạt cấp lô** (`L-XY`, `L-YAW`, `L-SIZE`, `L-Z`) phát sinh từ hiệu chuẩn cảm biến hoặc hậu xử lý pipeline, có thể gỡ hàng trăm box chỉ bằng 1 lệnh `fix_lot.py` nhưng nếu không kiểm định trước sẽ phá hỏng toàn bộ tập huấn luyện.

## 5. Chưa xem

- **`Pedestrian` (tổng `49` box trên 6 lô):** Chưa mở soi trực tiếp `Pedestrian` trong T4 (vì mỗi lô chỉ có `5–13` box, không đủ thống kê mạnh bằng `Car`/`Cyclist`); phần này sẽ được phủ bổ sung trong mẫu rút ngẫu nhiên `60` box QC ở T6 (`ket-qua/qc.csv`).
- **Box ngoài bán kính `50 m` và dải `30–50 m` bị che khuất nặng:** Các lượt soi T4 ưu tiên dải `5–30 m` để có cụm điểm LiDAR và hình ảnh camera rõ nét; các vật ở `30–50 m` có ít điểm nên vẫn có rủi ro sót `E5` (vật thật bị model bỏ qua) hoặc nhầm class `E4`.
- **Trường hợp thiếu vật (`E5` toàn cảnh) cho `Truck/Bus` trên `lo1, lo3–lo6`:** Chưa rà quét toàn bộ 30 frame của 5 lô PointPillars để đếm tổng số `Truck/Bus` bị model bỏ sót, mới khẳng định qua thống kê `0` hộp `Truck/Bus` so với `lo2` và kinh nghiệm Day 24.

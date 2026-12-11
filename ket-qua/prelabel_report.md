# Pre-label có tiết kiệm công không · Nhóm 49

Frame Day 24 đã đo: `s04f52` · bản CSV sau khi sửa: `local/t1_final.csv` (bản sửa lượt T `r1_L1_T.csv` từ Day 24; đối chiếu với Day 24 `v1` `local/day24_v1.csv` = `r2_L1_K2.csv`) · lệnh: `python scripts/prelabel.py cost local/t1_pre.csv local/t1_final.csv --frame s04f52`

| So sánh | Giữ nguyên | Sửa | Xóa | Thêm | Công sửa (0,3·xóa + 1·thêm + 0,5·sửa) |
|---|---:|---:|---:|---:|---:|
| pre-label → bản bạn sửa (`t1_final.csv`) | 7 | 2 | 4 | 1 | **3,2** |
| pre-label → Day 24 v1 (`day24_v1.csv`) | 7 | 2 | 4 | 1 | **3,2** |
| bản bạn sửa → Day 24 v1 | 9 | 1 | 0 | 0 | **0,5** |

Vẽ mới toàn bộ tốn `1 × 10 = 10,0` công. Sửa pre-label tiết kiệm được: **6,8 công (`68,0%`)** so với vẽ mới từ đầu (chỉ tốn `3,2 / 10,0`, tuy nhiên vẫn phải rà và xóa `4/13` hộp ma ở ngưỡng score thấp và chỉnh `2` hộp ngược hướng/lệch đáy; sau lượt sửa đầu còn lệch `0,5` công cho `1` hộp `E2` ở `v1`).

Một lỗi `checks.py` bắt được: `R_DAY` (`E2`) bắt đúng hộp `p7` (`#6491`, `Car`, `r = 16,8 m`, đáy lơ lửng `+0,43 m` ở view bên). · Một lỗi nó bỏ sót: `R_YAW_PCA` bỏ sót `p2` (`#6486`, `Car`, `r = 6,4 m`, ngược hướng `179,8°`, `E1`) và `p7` (`#6491`, ngược hướng `176,7°`), đồng thời `R_PTS` bỏ sót hộp ma `p13` (`r = 1,1 m`, rơi lên cụm điểm xe chủ) và vật thật bị thiếu (`added = 1`, `E5`).

## 3 box tôi tin

| Frame | box_id | Class | pp_score | Vì sao tin |
|---|---|---|---|---|
| s04f52 | p1 | Car | 0.97 | `Car` ở cự ly gần `8,6 m`, kích thước `4,34 × 1,75 × 1,37 m` sát Bảng 4.3, giữ nguyên `0,00 m` lệch tâm và `0,0°` lệch yaw ở bản `v1`. |
| s04f52 | p3 | Car | 0.94 | `Car` ở `26,6 m`, kích thước `4,43 × 1,75 × 1,45 m` nằm gọn trong Bảng 4.3, cụm điểm LiDAR rõ, giữ nguyên ở bản `v1`. |
| s04f52 | p4 | Car | 0.93 | `Car` ở `33,0 m`, kích thước `4,02 × 1,85 × 1,54 m` khớp mặt đường và cụm điểm, giữ nguyên ở bản `v1`. |

## 3 box tôi không tin

| Frame | box_id | Class | pp_score | Vì sao không tin |
|---|---|---|---|---|
| s04f52 | p13 | Car | 0.41 | Hộp ma (`E6`) ở `r = 1,1 m` đè ngay lên vùng xe thu dữ liệu (ego vehicle), điểm tin cậy thấp, phải xóa bỏ. |
| s04f52 | p12 | Car | 0.43 | Điểm tin cậy thấp (`0,43`), tâm `z = -0,39 m` lơ lửng bất thường so với mặt đường (`-1,74 m`), là hộp ma phải xóa. |
| s04f52 | p2 | Car | 0.95 | Dù `pp_score` rất cao (`0,95`) và gần (`6,4 m`), box vẫn bị ngược đầu `179,8°` (`E1`) — chứng tỏ không thể tin hướng yaw chỉ dựa vào score mà phải xem ảnh camera. |

Tôi tin model ở **vị trí và kích thước cơ bản của lớp `Car` trong bán kính `≤ 35 m` khi `pp_score ≥ 0,85`** (giữ nguyên được `6/7` box tin cậy cao ở `s04f52`, tiết kiệm `68%` công), nhưng **không tin** ở các box có `pp_score < 0,55` (tỉ lệ hộp ma cao: xóa `4/5` box có score `0,41–0,55`), lớp xe lớn (`Truck`/`Bus`, `0%` recall ở Day 24), và **hướng yaw `180°`** ngay cả khi score cao (`p2` có `sc = 0,95` vẫn ngược đầu).

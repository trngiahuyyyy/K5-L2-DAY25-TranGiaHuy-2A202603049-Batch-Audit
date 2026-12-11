# Báo cáo nhóm · Day 25

- **Mã nhóm & lớp:** Nhóm `49` · Lớp `L2A` (làm bài cá nhân — mã HV `2A202603049`, MSSV số `202603049`)
- **Phân công:** Xem chi tiết trong [TEAM.md](../../TEAM.md) (`P1` — Trần Gia Huy phụ trách trọn bộ 6 lô qua đủ 3 vòng T4, viết script T3, lập báo cáo T5, chạy QC T6 và hoàn thiện slide/báo cáo).

## 1. Bảng tổng hợp 6 batch

| Lô | Chẩn đoán ban đầu | Phép sửa giữ lại (`fix_lot.py`) | Kết quả tái kiểm script (`batch_report_sau_sua.json`) | Kết quả QC (`ket-qua/qc.csv`, `seed="49"`) | Quyết định | Nguyên nhân gốc |
|---|---|---|---|---|---|---|
| **`lo1`** | `L-XY` (toàn lô `220` box: `point_gain=+51,1%`, `in_dxy_cyc=0,321 m`) | `lo1_fixed.json` (`--dx -0.40 --dy 0.35`) | `L-NONE` (`gain=0,0%`, `in_dxy_cyc=0,025 m`, `+4 909` điểm LiDAR trong hộp) | `9` box: `1 OK`, `8 E6 chinh`, `0` lỗi `E7`, `0 nang` | **Release** | cảm biến *(đã sửa)* |
| **`lo2`** | `L-NONE` (`Car 4,39×1,83×1,56 m`, `b−g=+0,079 m`, `XY gain=0%`) | Giữ nguyên gốc | `L-NONE` | `9` box: `6 OK`, `1 E6 chinh`, `2 E4 nhe`, `0 nang` | **Release** | — |
| **`lo3`** | `L-YAW` (`Cyclist`, `38` box: `7/17=41,2%` ngược `Car`, `4/5` camera ngược `180°`) | `lo3_fixed.json` (`--class Cyclist --dyaw 3.14159265`) | `L-NONE` (`opp_8m=3/17=17,6%`, `opp_parallel=30,0%`) | `9` box: `2 OK`, `6 E6 chinh`, `1 E1 chinh` (Car 40 m), `0 E1 Cyclist` | **Release** | quy trình *(đã sửa)* |
| **`lo4`** | `L-SIZE` (`Car`, `135` box: `3,54×1,49×1,27 m`, `0%` Bảng 4.3, `E3=35,6%`) | `lo4_fixed.json` (`--class Car --scale-l/w/h 1.17 --keep-base`) | `L-NONE` (`4,14×1,74×1,49 m`, `in43=60,7%`, `E3=0,7%`) | `8` box: `2 OK`, `4 E6 chinh`, `1 E1 chinh`, `1 E4 chinh`, `0 nang` | **Release** | quy trình *(đã sửa)* |
| **`lo5`** | `L-NONE` (`Car 4,12×1,74×1,50 m`, `b−g=+0,143 m`, `XY=0%`, `Cyc opp=13%`) | Giữ nguyên gốc | `L-NONE` | `12` box: `4 OK`, `7 E6 chinh`, `1 E4 nhe`, `0 nang` | **Release** | model *(lỗi lẻ chung)* |
| **`lo6`** | `L-Z` (toàn lô `192` box: `Car base=-1,23`, `b−g=+0,518 m`, `Cyc +0,555 m`) | `lo6_fixed.json` (`--dz -0.45`) | `L-NONE` (`Car base=-1,68 m`, `b−g=+0,068 m`; `Cyc b−g=+0,105 m`) | `13` box: `4 OK`, `8 E6 chinh`, `1 E1 chinh`, `0 E2`, `0 nang` | **Release** | cảm biến *(đã sửa)* |

## 2. Dẫn chứng trong thư mục bài nộp ([ket-qua/](../../ket-qua/))

- **T1 (Đo mốc đối chiếu Day 24 `s04f52`):** [prelabel_report.md](../../ket-qua/prelabel_report.md) — công sửa `3,2` so với vẽ mới `10,0` (tiết kiệm **`68,0%`**), đối chiếu `checks.py` Day 24.
- **T2 (Kế hoạch & ngân sách):** [audit_plan.md](../../ket-qua/audit_plan.md) — push trước hạn (`95652e3`), tổng ngân sách `40`, ghi rõ 2 dòng `thay đổi` có giờ và lý do ở mục 5.
- **T3 (Script đo cả lô):** [batch_checks.py](../../src/batch_checks.py), [batch_report.json](../../ket-qua/batch_report.json), [flags.csv](../../ket-qua/flags.csv) (`516` cờ ban đầu), [script_note.md](../../ket-qua/script_note.md) — bắt đúng cả `4/4` lô lỗi (`lo1:L-XY`, `lo3:L-YAW`, `lo4:L-SIZE`, `lo6:L-Z`), không báo nhầm `lo2` và `lo5`.
- **T4 (Mở box, sửa & xác minh):** [audit_log.csv](../../ket-qua/audit_log.csv) (tổng **`30/40`** lượt `opened=Y`, dư `10`), [fix_log.csv](../../ket-qua/fix_log.csv), 4 tệp `lo1/lo3/lo4/lo6_fixed.json`, và [batch_report_sau_sua.json](../../ket-qua/batch_report_sau_sua.json) (`0/6` lô còn cờ, cờ box giảm `516 → 395`).
- **T5 (Báo cáo lỗi model & phiếu lỗi):** [model_defect_report.md](../../ket-qua/model_defect_report.md) và 4 phiếu [TK-1.md](../../ket-qua/tickets/TK-1.md) (`30` hộp ma xe chủ `r < 2 m`), [TK-2.md](../../ket-qua/tickets/TK-2.md) (hộp ma cây/hàng rào), [TK-3.md](../../ket-qua/tickets/TK-3.md) (`0%` recall `Truck/Bus`), [TK-4.md](../../ket-qua/tickets/TK-4.md) (tổng hợp 4 lỗi cả lô pipeline/cảm biến).
- **T6 (QC & Quyết định):** [qc.csv](../../ket-qua/qc.csv) (`60/60` box hợp lệ, `≥ 8` box/lô), [decision.md](../../ket-qua/decision.md), [diagnosis.json](../../ket-qua/diagnosis.json) — đã khóa tại tag `lock-d25` (`72b3bdc`).
- **T7–T8 (Slide & báo cáo cá nhân):** [present.pdf](../../ket-qua/present.pdf) (5 slide biểu đồ/bảng, không chèn ảnh VF) và [202603049_TranGiaHuy.md](202603049_TranGiaHuy.md).

## 3. Kết luận sau tự đối chiếu và điều bỏ sót

- **Giữ nguyên quyết định `Release` cho cả 6 lô** (không tạo `verdict_revised.json`): toàn bộ 4 lỗi cả lô (`L-XY`, `L-YAW`, `L-SIZE`, `L-Z`) đã được sửa dứt điểm trong dung sai và xác minh lại trên CVAT lẫn script (`0/6` lô còn cờ); tỉ lệ `E6` cao (`50–89%`) trong QC là đặc tính nền giống nhau trên mọi lô PointPillars kể cả lô sạch `lo5` (`7/12 = 58,3%`), đã chuyển đội model qua `TK-1` và `TK-2` đúng quy tắc README.
- **Điều bỏ sót & bài học rút ra:** (1) Ban đầu chọn 3 box `Cyclist` ở `lo3` chỉ theo khoảng cách mà không lọc `score ≥ 0,5`, dẫn tới gặp 2 box score thấp (`0,27–0,37`, trong đó 1 hộp ma trên cây) làm kết quả Vòng 2 lửng lơ và phải dùng thêm 4 lượt dự phòng; (2) chưa mở soi trực tiếp `Pedestrian` ở T4 (đã bù một phần ở T6 QC với 4 mẫu `Pedestrian`); (3) ngưỡng starter `REF_BASE` và ngưỡng `0,30 m` suýt báo nhầm `L-Z` trên `Cyclist` đỗ trên vỉa hè ở `lo1`/`lo4` trước khi hiệu chỉnh lên `0,35 m` kết hợp kiểm tra nóc `top − p98`.

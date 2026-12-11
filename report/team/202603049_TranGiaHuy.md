# Báo cáo cá nhân · Day 25

- **Họ và tên:** Trần Gia Huy
- **MSSV (khớp `TEAM.md`):** `202603049` *(mã học viên đầy đủ: `2A202603049`)*
- **Mã vai:** `P1` · **Nhóm:** `49` · **Lớp:** `L2A` (làm bài cá nhân)
- **Phần việc đã thực hiện:** Toàn bộ dây chuyền Day 25 trên cả 6 lô (`lo1`–`lo6`): cài môi trường, giải mã dữ liệu và đẩy 10 task CVAT (`6` lô gốc + `4` lô sau sửa), đo mốc đối chiếu T1 (`s04f52`), lập và push kế hoạch T2 (`audit_plan.md`), viết 4 quy tắc cấp lô trong `src/batch_checks.py`, thực hiện `30/40` lượt mở box xác nhận & xác minh T4, chạy `fix_lot.py` sửa `4` lô (`lo1`, `lo3`, `lo4`, `lo6`), lập báo cáo lỗi model + `4` phiếu lỗi T5, chấm `60` box QC T6, chốt `decision.md`/`diagnosis.json`, khóa `lock-d25` và hoàn thiện slide `present.pdf`.

## 1. Phiếu cá nhân (ghi nhận trong quá trình làm bài)

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
|---|---|---|---|
| **T1 · Frame đo mốc đối chiếu (`s04f52`)** | Pre-label PointPillars tiết kiệm **`68,0%`** công sửa (`3,2` vs `10,0` vẽ mới) nhưng không thể tin mù quáng vào score. | Giữ `7`, sửa `2`, xóa `4`, thêm `1`; `p2` (`sc = 0,95`) vẫn ngược đầu `179,8°`, `p13` (`r = 1,1 m`) là hộp ma đè xe chủ. | Luôn kiểm camera cho hướng `180°` và tách lỗi hộp ma chung của model khỏi lỗi cả lô. |
| **Vòng 1 · Đọc báo cáo script (`lo1`–`lo6`)** | 4 lô nghi lỗi cả lô (`lo1:L-XY`, `lo3:L-YAW`, `lo4:L-SIZE`, `lo6:L-Z`), 2 lô sạch (`lo2`, `lo5`). | `lo1` tăng `+51,1%` điểm khi dịch `(-0,40, +0,30)`; `lo3` `7/17` Cyclist ngược `Car`; `lo4` `Car` `0%` Bảng 4.3; `lo6` `b−g = +0,52 m`. | Mở tối đa 3 box/lô trên CVAT để xác nhận trực quan (đặc biệt ảnh camera cho `lo3`). |
| **Vòng 2 · Mở box và sửa (`lo1`–`lo6`)** | Xác nhận & sửa `4` lô (`lo1`, `lo3`, `lo4`, `lo6`), giữ nguyên `lo2`, `lo5`. | `lo1` 3/3 lệch XY cùng hướng; `lo4` 2/2 Car co lọt; `lo6` 2/2 Car bay `0,5 m`; `lo3` 3 box đầu lửng (`1` đúng / `1` ngược / `1` cây), mở thêm `4` box dự phòng xác nhận `4/5` Cyclist thật ngược `180°` và `Car` đúng hướng. | Đẩy 4 task `-fixed` lên CVAT và mở thêm 2 box mới/lô ở Vòng 3 để xác minh. |
| **Vòng 3 · Xác minh sau sửa (`lo1`, `lo3`, `lo4`, `lo6`)** | Cả 4 phép sửa đều đưa lô về trạng thái sạch (`0/6` cờ trong `batch_report_sau_sua.json`). | `lo1-fixed` 2/2 khớp Top view; `lo4-fixed` 2/2 ôm vừa thân & nóc; `lo6-fixed` 2/2 đáy sát đất; `lo3-fixed` `s01f33:p9` quay đúng đầu xe (`s03f45:p17` là cây `E6`). | Rút mẫu QC `60` box (`seed="49"`) kiểm độc lập trên tệp cuối để chốt quyết định. |
| **Một cảnh báo của script mà tôi cho là nhầm** | Cảnh báo `L-Z` trên `Cyclist` của `lo1` và `lo4` (khi dùng `REF_BASE` hoặc ngưỡng `b−g > 0,30 m`). | `lo1_fixed Cyclist` có `base = -1,18 m`, `b−g = +0,314 m` nhưng `top − p98 = -0,231 m` và `Car` ở `lo1` sát đất (`+0,077 m`) — nguyên nhân do vỉa hè/tán cây cao hơn mặt đường. | Nâng ngưỡng `|median(base − ground_z)|` lên `0,35 m`, kiểm đồng thời `REF_BASE` và `ground_z`, ghi rõ vào `script_note.md` & dòng `thay đổi` ở `audit_plan.md`. |
| **Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa / gắn lỗi** | Các box ở `lo3` (`s03f45:p3`, `pp_id=957`, `s03f45:p17`, `pp_id=474`) và `lo4` (`s04f07:p2`, `pp_id=698`), `lo5` (`s01f40:p19`), `lo6` (`s03f57:p23`). | Trên LiDAR có đủ điểm và kích thước hợp lệ nên script không gắn cờ `E6`, nhưng khi đối chiếu ảnh camera đều là thân cây hoặc hàng rào ven đường. | Ghi vào `audit_log.csv` (`E6`) và lập phiếu `TK-2` đề nghị đội model nâng ngưỡng score & hard-negative mining. |

**Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu:**
- **Quyết định đã đổi sau khi mở box (đưa lên Slide 4):** Sau 3 lượt mở đầu tiên ở `lo3` (`pp_id=802` không ngược, `787` ngược, `957` là cây), mình **tạm dừng không chạy xoay ngay** mà dùng 4 lượt dự phòng mở `3` `Cyclist` score cao (`0,66–0,88`) và `1` `Car` đối chứng (`0,94`). Cả `3/3` `Cyclist` score cao đều ngược `180°` còn `Car` đúng hướng, giúp chốt chắc chắn `L-YAW` riêng cho `Cyclist` thay vì đoán mò hay bỏ sót.
- **Điểm cần lưu ý sau tự đối chiếu:** Chọn box mẫu ở T4 nên ưu tiên lọc `score ≥ 0,50` và `r ≥ 5 m` ngay từ đầu để tránh tiêu tốn lượt soi vào hộp ma trên cây/xe chủ, và cần bổ sung kiểm mẫu `Pedestrian` sớm hơn thay vì chờ tới T6 QC.

---

## 2. Exit ticket

1. **Lỗi cả lô của lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh kết luận của bạn.**
   - **Khác biệt bản chất:** Lỗi một box (lỗi lẻ `E1`–`E8`, ví dụ một hộp ma `E6` trên cây ở `lo5 s01f40:p19` hay một xe bị ngược đầu lẻ ở `r = 40 m`) xảy ra rải rác, không theo quy luật chung và phải sửa từng box riêng lẻ; trong khi **lỗi cả lô (`L-*`)** là sai lệch **có hệ thống, cùng kiểu, cùng chiều** lặp lại trên toàn bộ một class đủ lớn hoặc cả lô, nổi bật hẳn so với các lô khác của cùng model và thường sửa triệt để được bằng **một phép biến đổi hình học chung** (`fix_lot.py`).
   - **Ví dụ kiểm chứng được:** Mã **`L-SIZE`** trên class `Car` của **`lo4`** (`n = 135` box trong `≤ 50 m`): trung vị kích thước `l × w × h = 3,54 × 1,49 × 1,27 m`, tỉ lệ nằm trong Bảng 4.3 là **`0,0%`** (`0/135`) và tỉ lệ cờ `E3 = 35,6%`, hụt đều `~14–15%` ở cả 3 chiều so với 4 lô PointPillars còn lại (`lo1, lo3, lo5, lo6` đều có `Car ≈ 4,03 × 1,73 × 1,50 m`, `53–69%` trong Bảng 4.3), trong khi `Cyclist` của chính `lo4` vẫn đạt `96,7%`. Bất kỳ ai chạy `python src/batch_checks.py data` và mở 2 `Car` thật (`lo4 s03f52:p14`, `s02f06:p12`) đều xác minh được ngay kết luận này.

2. **Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác.**
   - **Tiêu chí giữ hay hoàn tác:** Chỉ **giữ** tệp `lo<n>_fixed.json` khi thỏa đồng thời 3 điều kiện: (a) chạy lại `batch_checks.py data --fixed ket-qua` cho thấy cờ cấp lô `L-*` biến mất và chỉ số mục tiêu dịch chuyển sát mức chuẩn/các lô sạch (không làm phát sinh lỗi hàng loạt mới ở chiều khác); (b) tổng số cờ từng box giảm rõ rệt; và (c) mở kiểm tra trực quan trên **ít nhất 2 box mới khác** (chưa dùng để ước lượng tham số ở Vòng 2, khác frame) trên CVAT xác nhận khớp cụm điểm/camera. Nếu chỉ số tệ đi hoặc kiểm trực quan thấy lệch nặng hơn thì **hoàn tác** ngay (xóa khỏi `ket-qua/` và đưa bản thử vào `local/`).
   - **Ví dụ chỉ số trước và sau sửa (`lo1` — `L-XY`, `--dx -0.40 --dy 0.35`):**
     - **Trước sửa:** `point_gain_ratio = +51,1%` (`9 533 → 14 409` điểm LiDAR trên mặt đất rơi vào hộp nếu dịch), vector lệch trung vị trên `Cyclist` `in_dxy_norm_cyclist = 0,321 m` (`dx = +0,213, dy = -0,240 m`).
     - **Sau sửa:** `point_gain_ratio = 0,0%` (tổng điểm trong hộp thực tế tăng lên `14 442` điểm, `+51,5%`), `in_dxy_norm_cyclist = 0,025 m`, cờ `L-XY` biến mất hoàn toàn ở `batch_report_sau_sua.json`.
     - **Xác minh trên 2 box khác:** Đẩy `ket-qua/lo1_fixed.json` lên task mới (`D25-49-lo1-fixed`, Task 44) và mở 2 box `Car` chưa từng mở ở 2 frame mới (`s01f29:p2`, `pp_id=122` và `s03f21:p7`, `pp_id=91`) trên Top view → cả `2/2` hộp ôm khít cụm điểm LiDAR xe, nên giữ bản sửa.

3. **Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
   - Vì ngưỡng QC tối thiểu là `≥ 8` box mỗi lô trong bán kính ngang `50 m`, khi lô sau sửa chỉ còn `7` box đủ điều kiện: nhóm kiểm tra hết cả `7` box đó (lệnh `qc_sample.py draw` sẽ tự bù `1` box từ lô khác để đủ tổng `60`), **bắt buộc chọn quyết định `Hold` và giữ nguyên `Hold` cho đến lúc nộp cuối (`submit-d25`)**.
   - **Ghi ở đâu:** Ghi trường **`"qc_shortfall"`** (chuỗi mô tả lý do, ví dụ `"qc_shortfall": "Còn 7 box trong bán kính 50 m sau sửa"`) cùng **`"root_cause"`** hợp lệ (`nhãn` / `model` / `cảm biến` / `quy trình`) ngay trong mục của lô đó tại **`ket-qua/diagnosis.json`**, đồng thời nêu rõ số lượng mẫu thực tế và lý do giữ `Hold` trong **`ket-qua/decision.md`**.

# TEAM · Day 25

- Mã nhóm: 49
- Lớp: L2A

Mỗi người có một mã vai `P1` … `P5`; dùng đúng mã này trong mọi nhật ký. Làm bài cá nhân: thành viên `P1` phụ trách toàn bộ 6 lô (`lo1` … `lo6`) trên một máy và vẫn thực hiện tuần tự đủ 3 vòng T4 (đọc báo cáo script → mở box & sửa → xác minh trên box khác).

## Thành viên

Mỗi người một dòng. Giữ nguyên cột MSSV dạng số vì `labkit` đối chiếu cột này với tên tệp báo cáo cá nhân (`2A202603049` dùng phần số `202603049` để khớp regex `[0-9]+` của `labkit`).

| MSSV | Họ và tên | Mã vai | Phần việc |
| --- | --- | --- | --- |
| 202603049 | Trần Gia Huy (mã HV: 2A202603049) | P1 | Làm cá nhân toàn bộ 6 lô (lo1–lo6): T1–T8, script, audit/fix, báo cáo lỗi model, QC, quyết định, slide |

## Chia vòng

**Nhóm 3 người**

| Vòng | P1 | P2 | P3 |
| --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3, lo4 | lo5, lo6 |
| 2 · Mở box và sửa | lo5, lo6 | lo1, lo2 | lo3, lo4 |
| 3 · Xác minh sau sửa | lo3, lo4 | lo5, lo6 | lo1, lo2 |

**Nhóm 4 người**

| Vòng | P1 | P2 | P3 | P4 |
| --- | --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3, lo4 | lo5 | lo6 |
| 2 · Mở box và sửa | lo6 | lo1, lo2 | lo3, lo4 | lo5 |
| 3 · Xác minh sau sửa | lo5 | lo6 | lo1, lo2 | lo3, lo4 |

**Nhóm 5 người**

| Vòng | P1 | P2 | P3 | P4 | P5 |
| --- | --- | --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3 | lo4 | lo5 | lo6 |
| 2 · Mở box và sửa | lo6 | lo1, lo2 | lo3 | lo4 | lo5 |
| 3 · Xác minh sau sửa | lo5 | lo6 | lo1, lo2 | lo3 | lo4 |

| Vai trò | Thành viên |
| --- | --- |
| Phụ trách hướng dẫn: kế hoạch, mã lỗi, luật quyết định, nguyên nhân gốc | P1 (Trần Gia Huy) |
| Phụ trách script: `batch_checks.py`, `fix_lot.py` | P1 (Trần Gia Huy) |
| Phụ trách nhật ký: nhật ký mở box và sửa, ngân sách, báo cáo lỗi model, phiếu lỗi | P1 (Trần Gia Huy) |
| Phụ trách QC: QC ≥ 60 box, `qc.csv`, `decision.md` | P1 (Trần Gia Huy) |
| Thành viên thứ 5: nhắc giờ, đổi vòng, tên tệp, slide | P1 (Trần Gia Huy) |

Làm lô nào thì ngồi máy giữ task của lô đó; máy chung giữ đủ 6 lô (xem [RULES](RULES.md)). Mỗi người ghi một quyết định mình đã đổi sau khi mở box, đưa vào slide 4.

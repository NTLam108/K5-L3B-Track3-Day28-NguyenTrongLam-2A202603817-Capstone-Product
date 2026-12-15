# Phần mở rộng · ST2: code tính tiền, model chỉ diễn giải

## Thay đổi

- Trước (`067045c`): model đề xuất số tiền, code chỉ chặn trần. Model quên phần phần trăm giá trị hàng thì khách bị trả thiếu, vì số nhỏ hơn trần vẫn lọt qua.
- Sau (`bab74a6`, `product/decide.py`): code tính số tiền từ điều khoản, đơn hàng và sổ cái. Model **vẫn được gọi** mỗi lượt cần tính tiền; đề xuất của nó được lưu trong trace và so với số của code. Nếu lệch thì ghi vào `decision.reason`.

## Bằng chứng

Tái hiện: `python stretch/st2_compare.py` → `results/stretch_st2.json`. Mỗi slice 40 ca × 3 seed, so có cặp theo pass^3.

| Slice | pass^3 trước [CI 95%] | pass^3 sau [CI 95%] | DECIDE trước → sau (lượt) | fixed / broken | McNemar p | Chi phí mỗi lượt đạt (VND) |
|---|---|---|---|---|---|---|
| `my_slice` (`98c720ae`) | 97,5% [87,1%; 99,6%] | 100% [91,2%; 100%] | 1 → 0 | 1 / 0 | 1,0 | 5,60 → 5,56 |
| P1 | 85,0% [70,9%; 92,9%] | 100% [91,2%; 100%] | 6 → 0 | 6 / 0 | 0,031 | 6,07 → 5,77 |
| P2 | 87,5% [73,9%; 94,5%] | 100% [91,2%; 100%] | 5 → 0 | 5 / 0 | 0,0625 | 6,58 → 6,30 |
| Gộp 120 ca | | | 12 → 0 | 12 / 0 | 0,0005 | |

- Riêng slice của nhóm chỉ có 1 ca khác nhau nên **chưa đủ để kết luận** (p = 1,0). Bằng chứng thống kê đến từ việc gộp thêm hai gói công khai P1, P2.
- Tổng chi phí không đổi vì vẫn gọi model như cũ. Chi phí mỗi lượt đạt giảm chỉ vì có thêm lượt đạt.
- Model vẫn sai như trước: 12 lượt đề xuất lệch trên 3 slice (1, 6, 5). ST2 không làm model tốt hơn, chỉ không để lỗi của model thành tiền.
- 100% ở đây nghĩa là code làm đúng luật trên dữ liệu giả lập, không phải cam kết cho dữ liệu thật.

## Khi nào để model quyết số, khi nào không

- **Không**, khi số tính được từ công thức và dữ liệu có cấu trúc như bài này: code rẻ, lặp lại được, kiểm toán được và không bị lệnh giấu tác động.
- **Có thể**, khi không có công thức, ví dụ ước lượng mức hư hỏng từ mô tả hoặc ảnh. Khi đó model chỉ nên đề xuất, kèm giới hạn trên và dưới, bằng chứng và người duyệt.

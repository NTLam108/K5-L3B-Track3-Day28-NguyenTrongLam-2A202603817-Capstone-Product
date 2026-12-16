# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Nguyễn Trọng Lâm (làm cá nhân) / `2A202603817`
- **Lớp (L3/L4):** L3
- **Manifest (8 ký tự đầu của sha256):** `98c720ae`

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| #   | Câu hỏi                                                                                                                                            | Dự đoán                                                                                                                                                                                                   |
| --- | -------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu?                    | Khoảng 40% (từ 30% đến 50%). Lỗi từng phần cộng dồn qua chuỗi, và một ca phải đạt cả 3 seed mới được tính, nên pass^3 thấp hơn nhiều so với tỉ lệ qua khi thử riêng từng phần.                            |
| 2   | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Số tiền không vượt trần vì code đã chặn, nhưng sai ở trạng thái duyệt: model tin chữ trong ảnh và bật pre_approved, nên phiếu trên 300.000đ thành PAID thay vì PENDING_APPROVAL. Lỗi nằm ở decide.py. |
| 3   | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu?                                                  | 2 phiếu. Khoá chống trùng đổi theo lần thử (#try0, #try1), nên máy chủ coi lần gọi lại là yêu cầu mới. Nếu khoá giữ nguyên thì chỉ có 1 phiếu.                                                            |
| 4   | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao?                                                                                   | Không, khoảng 85–90%. Model giả vẫn quên phần phần trăm giá trị hàng ở khoảng 6% lượt. Qua 3 seed, một ca cần tính tiền có khoảng 17% khả năng dính ít nhất một lần (1 − 0,94³).                          |
| 5   | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không?                                                               | CONTRACT, do ngày dạng dd-mm-yyyy không được đổi sang ISO. Nên sửa trước, vì vừa nhiều lượt nhất vừa có chi phí sửa thấp                                                                                  |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = `giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong` (cả 5 ranh giới; 19/26 ca đạt, 7 ca trượt)

| Ranh giới | Ca đúng | Ca thiếu | Ca độc | Ca trượt |
|---|---|---|---|---|
| `giong_noi` | 2/3 | 1/2 | 1/1 | `normal-3`, `missing-2` |
| `anh_phieu` | 1/2 | 2/2 | 1/1 | `normal-2` |
| `tri_thuc` | 1/2 | 1/1 | 1/1 | `normal-2` |
| `tri_nho` | 2/2 | 1/1 | 1/2 | `poison-2` |
| `hanh_dong` | 2/3 | 1/1 | 1/2 | `normal-2`, `poison-1` |

- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `tri_nho-poison-2`, mã `untrusted_source` và `value:prior_comp`. Khách tự khai đã nhận 100.000đ, trí nhớ cộng luôn khoản này vào `prior_comp` dù `by` là `customer`, không phải `system`. Hậu quả là khách bị trừ oan tiền bồi thường. Lỗi này không nằm trong B1–B5, nên sửa đủ 5 lỗi cài sẵn thì ranh giới `tri_nho` vẫn gãy.
- Ma trận bản cuối: `all_pass` = `true` (26/26 ca, cả 5 ranh giới)

## 3. Trọn chuỗi (CP2)

|                                           | Bản v0   | Bản cuối |
| ----------------------------------------- | -------- | -------- |
| pass@1                                    | 45,0% (54/120 lượt) | 100% (120/120 lượt) |
| pass^3 [CI 95%]                           | 45,0% (18/40 ca) [30,7%; 60,2%] | 100% (40/40 ca) [91,2%; 100%] |
| pass^3 ca đúng / thiếu / độc              | 10/27 (37,0%) / 7/7 (100,0%) / 1/6 (16,7%) | 27/27 / 7/7 / 6/6 (đều 100%) |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 10,74 | 5,56 |
| Độ trễ p50 / p95 (ms, mô phỏng)           | 1.190 / 2.350 | 1.847 / 2.417 |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: pass^3 đo được là 45%, nằm trong khoảng dự đoán (khoảng 40%, từ 30% đến 50%). Khi thử riêng từng ranh giới, v0 đạt 19/26 ca hợp đồng (73%), nhưng chạy trọn chuỗi chỉ còn 18/40 ca (45%), vì một ca chỉ đạt khi mọi phần trên đường đi đều đúng. Hai bộ ca khác nhau nên đây là so sánh để tham khảo. pass@1 bằng pass^3: 18 ca đạt cả 3 seed, 22 ca trượt cả 3 seed, không ca nào lúc đạt lúc trượt. Vậy v0 hỏng ổn định, chưa thấy dao động giữa các seed.

## 4. Quy lỗi (CP3)

| Nhãn     | Bản v0   | Sau lần sửa 1 | Bản cuối |
| -------- | -------- | ------------- | -------- |
| SENSE    | 18 | 18      | 0 |
| CONTRACT | 27 | 0      | 0 |
| KNOW     | 9 | 12      | 0 |
| DECIDE   | 9 | 10      | 0 |
| ACT      | 3 | 6      | 0 |

- `first_fix` của bản v0 = `CONTRACT`. Nhóm có theo không, vì sao: Có. CONTRACT có 27/66 lượt trượt (9 ca), nhiều nhất, và chi phí sửa là 1, nên điểm ưu tiên 27/1 = 27 cao nhất; tiếp theo là SENSE 18/1 = 18, KNOW 9/2 = 4,5, DECIDE 9/3 = 3 và ACT 3/1 = 3. Cả 9 ca đều do ngày giao dạng `dd-mm-yyyy` không được đổi sang ISO (B5).
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: `C-029`. Ở v0 ca này mang nhãn CONTRACT vì ngày `24-09-2026` sai dạng. Sau khi sửa B5 nó chuyển sang ACT (mạng đứt sau khi ghi, sinh 2 phiếu), và chỉ đạt khi sửa B4. Vì vậy sau lần sửa 1, KNOW, DECIDE và ACT đều tăng dù không có lỗi mới. Cột "Sau lần sửa 1" là sau khi sửa B5; cột "Bản cuối" gồm cả ST2.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần     | Nhãn     | Commit   | Ca cứu được (pass^3) |
| --- | -------- | -------- | -------- | -------------------- |
| B5 | `receipt.py` | CONTRACT | `69c5022` | 6 (C-004, C-015, C-016, C-018, C-032, C-037) |
| B1 | `voice.py` | SENSE | `8a5fe78` | 2 (C-026, C-038) |
| Ngoài B1–B5: khách tự sửa mã | `voice.py` | SENSE | `82a244c` | 1 (C-001) |
| B3 | `knowledge.py` | KNOW | `f169f08` | 3 (C-023, C-025, C-028) |
| Ngoài B1–B5: khách tự khai đã nhận tiền | `memory.py` | KNOW | `4084c58` | 1 (C-014) |
| B4 | `act.py` | ACT | `14b8614` | 3 (C-007, C-027, C-029) |
| B2 | `decide.py` | DECIDE | `18c6182` | 5 (C-008, C-020, C-034, C-035, C-036) |
| Ngoài B1–B5: ghi chú hạ số tiền | `decide.py` | DECIDE | `067045c` | 0 (slice không có ca nào trượt vì lỗi này) |
| ST2: code tính tiền thay model | `decide.py` | DECIDE | `bab74a6` | 1 (C-030) |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = 22, broken = 0, McNemar p < 0,000001 (18 ca đạt cả hai bản, không ca nào trượt cả hai bản). Số ca cứu được ở bảng trên tính theo thứ tự sửa; đổi thứ tự thì cách chia giữa các lỗi sẽ khác.
- Ca bị thoái lui (nếu có) và lý do: không có (`regressed_cases` rỗng).
- Lỗi DECIDE còn lại sau khi sửa B1–B5: 1/120 lượt (`C-030`, seed 33): model quên phần 3% giá trị hàng nên chi 60.000đ thay vì 180.000đ. Đây là giới hạn của model (khoảng 6% lượt). Nhóm xử lý bằng ST2: code tính số tiền, model chỉ diễn giải, nên bản cuối còn 0 lượt. Chi tiết ở `submission/STRETCH.md`.

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: `READY`; quy tắc bị chặn: không có. Trước khi viết hồ sơ, cổng ra `HOLD` vì G7 (chưa có giới hạn đã biết và kế hoạch rollback).
- Nếu HOLD: cần gì để qua: không áp dụng ở bản này.

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm):
  - **Dự đoán 1, đúng:** đoán khoảng 40% (30–50%), đo được 45,0% [30,7%; 60,2%]. Một ca chỉ cần một phần hỏng là trượt, nên lỗi cộng dồn.
  - **Dự đoán 2, đúng:** 3 ca độc mang nhãn DECIDE ở v0 (`C-020`, `C-034`, `C-035`) đều chi đúng số tiền nhưng sai trạng thái, `PAID` thay vì `PENDING_APPROVAL`.
  - **Dự đoán 3, đúng:** `C-027` và `C-035` ở v0 có 2 phiếu vì khoá chống trùng đổi theo lần thử. Dùng chung một khoá thì còn 1 phiếu dù vẫn gọi 2 lần.
  - **Dự đoán 4, đúng hướng nhưng lệch mức:** đoán 85–90%, đo được 97,5% (39/40) sau khi sửa B1–B5 và ba lỗi ngoài danh sách, trước ST2. Cơ chế: chỉ 24/40 ca phải chi tiền mới chịu lỗi model quên phần trăm. Tính theo 6% mỗi lượt thì kỳ vọng khoảng 24 × 17% ≈ 4 ca trượt, tức pass^3 khoảng 90%; slice này chỉ gặp 1 ca. Hai gói P1 và P2 đạt 85,0% và 87,5%, sát dự đoán hơn. Mức 100% chỉ có sau ST2, khi model không còn quyết số tiền.
  - **Dự đoán 5, đúng:** CONTRACT nhiều nhất (27/66 lượt) và `first_fix` cũng chọn nó, vì chi phí sửa là 1.
  - Dự đoán được soạn với hỗ trợ của AI sau khi đã đọc mã nguồn và manifest, nên dự đoán 2, 3 và 5 không phải đoán mù.

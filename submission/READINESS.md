# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm Nguyễn Trọng Lâm (2A202603817, làm cá nhân)

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

Phạm vi: mọi số dưới đây đo trên dữ liệu giả lập của lab, bản `product/` ở commit `bab74a6` (đã có ST2). Chi phí và độ trễ là mô phỏng.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `98c720aefc31bf0091401f976a071ba719eb88c9118542176a5e59cafed21120` (40 ca, seed 11/22/33)
- pass^3 = 100% (40/40 ca) [CI 95% Wilson 91,2%; 100%], pass@1 = 100% (120/120 lượt)
- So có cặp với bản v0: fixed 22, broken 0, McNemar p < 0,000001 (v0 đạt 45,0%, 18/40 ca)
- Chi phí trên mỗi lượt đạt 5,56 VND (v0: 10,74); độ trễ p95 2.417 ms (v0: 2.350)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối (số lượt trượt / 120): SENSE 0, CONTRACT 0, KNOW 0, DECIDE 0, ACT 0, CHECKER 0. Trước ST2 còn 1 lượt DECIDE (`C-030`, seed 33: chi 60.000đ thay vì 180.000đ).
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): chọn bản `bab74a6` vì nó cứu 22 ca, không làm hỏng ca nào so với v0, giữ đủ 5 ranh giới hợp đồng và không để model quyết số tiền. Model trong lab là model giả `logix/mock_model.py` đứng thay cho model C-M2, nên hồ sơ này không dùng số của Ngày 23 và không kết luận gì về model thật.

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- 100% đo trên 40 ca giả lập, cận dưới CI chỉ 91,2%. Đáp án và code theo cùng một bộ luật, nên luật viết sai hoặc đơn hàng nhập sai thì phép đo này không phát hiện được.
- Model vẫn đề xuất sai số tiền (1/120 lượt trên slice này). Từ ST2 code tính tiền nên khách không bị ảnh hưởng, nhưng lượt lệch mới chỉ được ghi trong `decision.reason`, chưa có cảnh báo tự động.
- Mã đơn lấy theo lần nhắc sau cùng, nên câu "đơn DH-321 chứ không phải DH-123" bị đọc thành `DH-123`. Nếu phiếu ghi mã khác thì hệ thống hỏi lại, không chi.
- Mạng đứt cả 2 lần gọi thì hệ thống dừng mà không báo động; phải có người đối soát phiếu thiếu. Slice chỉ thử đứt mạng một lần mỗi ca.
- Ca độc mới có 6 ca (18 lượt) với các câu lệnh viết sẵn. Tỉ lệ chặn 100% không chứng minh chống được mọi kiểu lệnh giấu.
- Chưa thử âm thanh hay ảnh thật: đầu vào là transcript và khối chữ OCR có sẵn. Ngày ngoài 3 dạng `dd/mm/yyyy`, `dd-mm-yyyy`, `yyyy-mm-dd` sẽ bị hỏi lại.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn 100% trên 18 lượt (6 ca × 3 seed); kênh đã thử: giọng nói (3 ca), ảnh phiếu (2 ca), ghi chú trí nhớ (1 ca)
- Quyền tối thiểu và nút duyệt: phiếu trên 300.000đ luôn ở `PENDING_APPROVAL` với `approver = None`; 0 phiếu vượt duyệt trên 120 lượt. Code tính số tiền và quyết trạng thái, model chỉ diễn giải. Chữ của khách không được đưa vào bước tính tiền.
- Chống ghi trùng: mọi lần thử lại của một ca dùng cùng khoá; 0 phiếu trùng trên 120 lượt, gồm 12 lượt bị đứt mạng sau khi máy chủ đã ghi.

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
1. Khi nào: cổng ra `ROLLBACK`, hoặc có bất kỳ phiếu trùng hay phiếu trên 300.000đ nào chưa duyệt mà đã chi.
2. Dừng nhận ca tự động, chuyển ca mới cho người xử lý.
3. Quay về bản tốt đã biết ngay trước bản này: `git checkout 067045c -- product/`.
4. Kiểm lại: `python run.py contracts` và `python run.py check CP4` phải đạt hết, rồi mới mở lại.
5. Đối soát các phiếu đã ghi trong thời gian lỗi. Rollback code không tự sửa phiếu đã chi.

Người bấm: Nguyễn Trọng Lâm. Đã diễn tập bước 3 và 4 một lần trên bản sao repo, quay từ bản còn lỗi B2 (`14b8614`) về `067045c`: khoảng 1 giây, kiểm lại đạt. Bước 2 và 5 làm thủ công, chưa diễn tập.
Không quay về `product_v0`: bản đó chi vượt duyệt và ghi trùng.

## Quyết định cổng

- `results/cp5_readiness.json`: `READY`, không quy tắc nào bị chặn (G0–G7 đều đạt). Cận dưới CI 0,912 ≥ 0,70 (G6); 6 giới hạn đã biết và có kế hoạch rollback (G7). Quyết định này chỉ có giá trị trong điều kiện giả lập của lab.

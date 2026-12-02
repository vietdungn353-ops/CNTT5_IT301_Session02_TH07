# Phân tích và thiết kế: đối soát VNPAY

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem tóm tắt | Không có | Số giao dịch và tổng tiền của 2 sổ (`Hệ thống: ...`, `Ngân hàng: ...`) | Sổ rỗng (Bẫy 2): `0 giao dịch, tổng 0đ` |
| 2. Thêm giao dịch | Chọn sổ (`1`/`2`), mã (`str`), số tiền (`str`) | `Đã thêm <MÃ> <tiền>. Sổ có <n> giao dịch.` | Menu phụ sai (Bẫy 5): `Lựa chọn không hợp lệ.`; sai mã/trùng mã/sai tiền (Bẫy 3): `Lỗi: <thông báo tương ứng>` |
| 3. Đối soát | Chọn giải pháp (`1`/`2`) | 3 dòng: `Chỉ có ở hệ thống`, `Chỉ có ở ngân hàng`, `Lệch số tiền` (xếp tăng dần) | Menu phụ sai: `Lựa chọn không hợp lệ.`; nhóm rỗng / sổ rỗng (Bẫy 2): `(không có)`; giữ nguyên 2 sổ (Bẫy 1, 4) |
| 4. Đo so sánh | Không có | Bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` với `1000, 2000, 4000` | Không có |
| 5. Thoát | Chọn `5` (hoặc số khác `1-5`) | `Đã lưu biên bản đối soát. Tạm biệt!` và dừng | Menu chính sai (Bẫy 5): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình
1. Khởi tạo 2 sổ mẫu bằng `make_books()`.
2. Lặp vô hạn `while True`: in menu chính, đọc lựa chọn `1-5`.
3. Rẽ nhánh `if/elif`: gọi chức năng tương ứng (`1` tóm tắt, `2` thêm giao dịch có bắt `ValueError`, `3` đối soát theo giải pháp 1 hoặc 2, `4` đo `benchmark`, `5` thoát vòng lặp); nhập sai thì báo lỗi và lặp lại.

## 3. Hai giải pháp đối soát

### Giải pháp 1
- **Ý tưởng:** Lấy từng giao dịch của sổ hệ thống dò tuần tự toàn bộ sổ ngân hàng để tìm giao dịch trùng mã (lệch tiền) hoặc chỉ có ở hệ thống; sau đó dò ngược từ sổ ngân hàng sang hệ thống để tìm mã chỉ có ở ngân hàng; cuối cùng sắp xếp 3 kết quả.
- **Minh họa dữ liệu mẫu:** `VP1001` dò sang ngân hàng thấy khớp `150.000đ`; `VP1003` thấy lệch (`89.000đ` vs `98.000đ`); `VP1005` dò hết không thấy -> chỉ có ở hệ thống; dò ngược thấy `VP1004` chỉ có ở ngân hàng.
- **Mã giả:**
```text
Lặp từng tx trong system:
    Tìm mã tx trong bank; nếu không thấy -> thêm vào only_system; nếu lệch tiền -> thêm vào diff
Lặp từng tx trong bank:
    Tìm mã tx trong system; nếu không thấy -> thêm vào only_bank
Sắp xếp 3 list và trả về
```

### Giải pháp 2
- **Ý tưởng:** Đưa hai sổ vào hai `dict` (`system_map`, `bank_map`) với khóa là mã giao dịch và giá trị là số tiền để tra cứu từng mã trong `O(1)`, sau đó duyệt một lượt mỗi sổ để phân loại và sắp xếp 3 kết quả.
- **Minh họa dữ liệu mẫu:** `bank_map["VP1003"] = 98000` tra ngay khi duyệt `system` thấy `89000 != 98000` -> vào `diff`; `VP1005 not in bank_map` -> vào `only_system`; `VP1004 not in system_map` -> vào `only_bank`.
- **Mã giả:**
```text
Tạo bank_map từ bank; tạo system_map từ system
Lặp từng (mã, tiền) trong system: tra bank_map[mã] để phân vào only_system hoặc diff
Lặp từng (mã, _) trong bank: nếu mã không có trong system_map -> vào only_bank
Sắp xếp 3 list và trả về
```

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | `O(n²)` (chậm: `340.4 ms` với `n = 4.000`) | `O(n log n)` tổng thể, đối soát `O(n)` (`0.9 ms` với `n = 4.000`) |
| Bộ nhớ phụ | `O(n)` (lưu các list kết quả) | `O(n)` (thêm 2 `dict` lưu 2 sổ) |
| Độ dễ đọc | Rất đơn giản (2 vòng `for` lồng nhau) | Dễ đọc, dùng `dict` cơ bản |
| Dễ bảo trì | Dễ sửa nhưng khó mở rộng khi dữ liệu lớn | Tách rõ bước lập bảng tra cứu và phân loại |
| Phù hợp ngày sale | Không phù hợp (100.000 giao dịch mất rất lâu) | Phù hợp (100.000 giao dịch chạy dưới 2 giây) |

Phiên bản Python, máy đo: Python 3.14.5, Windows

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 1.000 | 19.3 | 0.3 |
| 2.000 | 95.7 | 0.5 |
| 4.000 | 340.4 | 0.9 |

Lựa chọn và lý do: Chọn **Giải pháp 2** cho ngày sale vì nhanh hơn hàng trăm lần khi `n` tăng (`O(n log n)` so với `O(n²)`), xử lý tốt hơn 100.000 giao dịch trước giờ chốt sổ mà không làm thay đổi 2 sổ gốc.

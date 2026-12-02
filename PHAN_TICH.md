# Phân tích và thiết kế: Viettel Tower Access Log CLI

## 1. Dữ liệu

Mỗi lượt là cặp `[mã_thẻ, phút_trong_ngày]`, ví dụ `["VT1024", 485]`
tương ứng 08:05. Danh sách luôn được lưu theo thứ tự thời gian không giảm.
`make_logs()` trả về bản sao độc lập gồm 8 lượt từ 07:50 đến 13:30;
`make_big_logs(n)` tạo dữ liệu giả lập theo cùng cấu trúc.

## 2. Input/Output và luồng chương trình

| Chức năng | Input | Output / xử lý |
|---|---|---|
| Xem lượt gần nhất | Số nguyên dương `k` | In tối đa `k` lượt theo thứ tự mới nhất trước; nếu `k` lớn hơn số lượt thì in toàn bộ. |
| Ghi lượt mới | Mã `VT` + 4 chữ số và giờ `HH:MM` | Chuẩn hóa mã thành chữ hoa, chuyển giờ thành phút và thêm vào cuối nhật ký nếu hợp lệ. |
| Đếm lượt thẻ | Mã thẻ | In số lượt có mã trùng khớp, không phân biệt chữ hoa/thường khi nhập. |
| Giờ đông nhất | Không cần input thêm | In giờ có nhiều lượt nhất; nếu hòa chọn giờ sớm hơn. Bộ đếm chỉ có 24 phần tử. |
| Đo hiệu năng | Không cần input thêm | In thời gian trung bình mỗi lần gọi hai thao tác tra cứu ở n = 20.000, 40.000, 80.000 và tỉ lệ so với kích thước liền trước. |
| Thoát | Chọn `5` | In `Đã lưu nhật ký. Tạm biệt!` rồi kết thúc. |

Luồng: tạo nhật ký mẫu → in menu → đọc lựa chọn → chạy chức năng tương ứng
(lỗi input chỉ in thông báo, không thoát chương trình) → in lại menu. Chọn 5
kết thúc.

## 3. Xử lý các trường hợp biên

- Giờ sai định dạng hoặc ngoài khoảng 00:00–23:59 (gồm `7:05`, `24:00`,
  `08:60`, `08-30`): báo `Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59`.
- Giờ mới nhỏ hơn giờ cuối: không thêm và báo
  `Lỗi: Giờ quẹt không được sớm hơn lượt trước (<HH:MM>)`; giờ bằng giờ cuối
  được chấp nhận.
- Mã thẻ không gồm `VT` và đúng 4 chữ số: báo
  `Lỗi: Mã thẻ phải gồm VT và 4 chữ số`.
- `k` không phải số nguyên dương: báo
  `Lỗi: Số lượt phải là số nguyên dương`.
- Lựa chọn menu phụ không hợp lệ: `Lựa chọn không hợp lệ.`
- Lựa chọn menu chính không hợp lệ:
  `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`

## 4. Độ phức tạp

Gọi `n` là số lượt trong nhật ký, `k` là số lượt yêu cầu xem.

| Thao tác | Thời gian | Bộ nhớ phụ |
|---|---:|---:|
| Xem `k` lượt mới nhất | O(min(k, n)) | O(min(k, n)) cho danh sách kết quả |
| Ghi một lượt vào cuối | O(1) trung bình (amortized) | O(1) |
| Đếm lượt của một thẻ | O(n) | O(1) |
| Tìm giờ đông nhất | O(n + 24) = O(n) | O(24) = O(1), không tăng theo `n` |

## 5. Đo hiệu năng

Đo bằng `timeit`; mỗi số trong bảng là trung bình của 10 lần gọi, lấy kết quả
nhanh nhất trong 5 lượt đo để giảm nhiễu. Việc khởi tạo dữ liệu nằm ngoài vùng
được tính thời gian. Đo trên Python 3.13.14:

| n | Đếm lượt một thẻ (ms) | Giờ đông nhất (ms) |
|---:|---:|---:|
| 20.000 | 1.01 | 2.36 |
| 40.000 | 2.40 (x2.4) | 4.78 (x2.0) |
| 80.000 | 3.88 (x1.6) | 9.55 (x2.0) |

Khi `n` tăng gấp đôi, cả hai thuật toán quét toàn bộ nhật ký nên thời gian kỳ
vọng tăng xấp xỉ 2 lần, phù hợp với O(n). Kết quả có thể lệch do nhiễu hệ điều
hành, tải máy, bộ nhớ đệm và chi phí cố định. Không kết luận từ một lần chạy:
nên lặp lại và so sánh nhiều lần đo đã kiểm soát số lần gọi; benchmark dùng
giá trị nhanh nhất trong 5 lượt lặp, mỗi lượt lấy trung bình 10 lần gọi.

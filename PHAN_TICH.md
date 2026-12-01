# Phân tích và thiết kế: đối soát đơn hàng

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `same_orders_v1(ours, carrier)` | `ours: list[str]`, `carrier: list[str]` — hai danh sách mã đơn hàng của Shopee và của đơn vị vận chuyển (không được sửa sau khi gọi hàm). | `bool`: `True` nếu hai danh sách có cùng các mã đơn sau khi chuẩn hóa bằng `normalize_code` và mỗi mã xuất hiện cùng số lần (không kể thứ tự); `False` nếu ngược lại. | - **Bẫy 1 (khác thứ tự, khác hoa/thường/khoảng trắng):** `True` nếu cùng mã và số lần.<br>- **Bẫy 2 (cùng tập mã, khác số lần):** `False`.<br>- **Bẫy 3 (khác số đơn):** `False` ngay sau khi so độ dài.<br>- **Bẫy 4 (cả hai rỗng `[]`, `[]`):** `True`.<br>- **Bẫy 5 (50.000 đơn, không sửa dữ liệu):** giữ nguyên hai list gốc nhưng thời gian chạy quá chậm (không đạt giới hạn 3 giây). |
| `same_orders_v2(ours, carrier)` | `ours: list[str]`, `carrier: list[str]` — hai danh sách mã đơn hàng (không được sửa sau khi gọi hàm). | `bool`: cùng kết quả với `same_orders_v1` cho mọi bộ dữ liệu (`True` nếu khớp, `False` nếu lệch). | - **Bẫy 1:** `True`.<br>- **Bẫy 2:** `False`.<br>- **Bẫy 3:** `False`.<br>- **Bẫy 4 (`[]`, `[]`):** `True`.<br>- **Bẫy 5 (50.000 đơn, không sửa dữ liệu):** trả về đúng trong ~0,034 giây (< 3 giây) và giữ nguyên hai list gốc. |
| `reconcile_message(ours, carrier)` | `ours: list[str]`, `carrier: list[str]` — hai danh sách mã đơn hàng cần đối soát (dùng giải pháp đã chọn là `same_orders_v2`, không sửa list gốc). | `str`: `"Khớp <n> đơn."` nếu hai danh sách khớp và có `n > 0` đơn; `"Lệch: có mã đơn không khớp."` nếu cùng số đơn nhưng có mã hoặc số lần xuất hiện khác nhau. | - **Bẫy 1:** `"Khớp <n> đơn."`.<br>- **Bẫy 2:** `"Lệch: có mã đơn không khớp."`.<br>- **Bẫy 3 (khác số đơn, kể cả khi chỉ một bên rỗng):** `"Lệch: số đơn khác nhau (<len(ours)> và <len(carrier)>)."`.<br>- **Bẫy 4 (cả hai rỗng `[]`, `[]`):** `"Chưa có đơn để đối soát."`.<br>- **Bẫy 5 (50.000 đơn, không sửa dữ liệu):** trả về `"Khớp 50000 đơn."` (hoặc thông báo lệch tương ứng) trong ~0,035 giây (< 3 giây), hai list gốc giữ nguyên. |

## 2. Giải pháp 1

**Ý tưởng:**
Kiểm tra độ dài hai danh sách trước; nếu khác nhau thì trả về `False` ngay. Với mỗi mã đơn trong `ours`, chuẩn hóa bằng `normalize_code`, sau đó duyệt toàn bộ `ours` và toàn bộ `carrier` để đếm số lần xuất hiện của mã đó (sau khi chuẩn hóa) ở mỗi bên. Nếu tồn tại bất kỳ mã nào có số lần xuất hiện khác nhau thì trả về `False`; ngược lại, sau khi kiểm tra hết `ours`, trả về `True` mà không tạo danh sách phụ và không làm thay đổi dữ liệu gốc.

**Minh họa trên ví dụ ở mục 1:**
Cho `ours = ["DH9001", "DH9002", "DH9003", "DH9004", "DH9005"]` và `carrier = ["DH9003", " dh9001", "DH9005", "DH9002", "DH9004 "]`.
1. Kiểm tra độ dài: `len(ours) == 5 == len(carrier)` → tiếp tục.
2. Xét `"DH9001"` (chuẩn hóa thành `"DH9001"`): đếm trong `ours` được `1`; đếm trong `carrier` (gặp `" dh9001"` chuẩn hóa thành `"DH9001"`) được `1` → `1 == 1`, tiếp tục.
3. Lần lượt xét `"DH9002"`, `"DH9003"`, `"DH9004"` (khớp `"DH9004 "`), `"DH9005"`: mỗi mã đều xuất hiện `1` lần ở cả hai danh sách.
4. Duyệt hết `ours` không phát hiện sai lệch → trả về `True`. Cả `ours` và `carrier` giữ nguyên ban đầu.

**Mã giả:**

```text
HÀM same_orders_v1(ours, carrier):
    NẾU độ_dài(ours) != độ_dài(carrier):
        TRẢ VỀ False

    VỚI MỖI raw_code TRONG ours:
        target_code = normalize_code(raw_code)

        count_ours = 0
        VỚI MỖI item TRONG ours:
            NẾU normalize_code(item) == target_code:
                count_ours = count_ours + 1

        count_carrier = 0
        VỚI MỖI item TRONG carrier:
            NẾU normalize_code(item) == target_code:
                count_carrier = count_carrier + 1

        NẾU count_ours != count_carrier:
            TRẢ VỀ False

    TRẢ VỀ True
```

## 3. Giải pháp 2

**Ý tưởng:**
Kiểm tra độ dài hai danh sách trước; nếu khác nhau thì trả về `False` ngay. Tạo hai danh sách mới chứa toàn bộ mã đã chuẩn hóa từ `ours` và `carrier` rồi sắp xếp cả hai theo thứ tự tăng dần (nhờ tạo bản sao nên không làm thay đổi hai danh sách gốc). Cuối cùng, duyệt so sánh song song từng cặp phần tử ở cùng vị trí `index`: nếu có vị trí nào khác nhau thì trả về `False`, nếu tất cả đều bằng nhau thì trả về `True`.

**Minh họa trên ví dụ ở mục 1:**
Cho `ours = ["DH9001", "DH9002", "DH9003", "DH9004", "DH9005"]` và `carrier = ["DH9003", " dh9001", "DH9005", "DH9002", "DH9004 "]`.
1. Kiểm tra độ dài: `len(ours) == 5 == len(carrier)` → tiếp tục.
2. Chuẩn hóa và sắp xếp hai danh sách bản sao:
   - `sorted_ours = ["DH9001", "DH9002", "DH9003", "DH9004", "DH9005"]`
   - `sorted_carrier = ["DH9001", "DH9002", "DH9003", "DH9004", "DH9005"]`
3. So sánh từng cặp theo chỉ số từ `0` đến `4`: `"DH9001" == "DH9001"`, `"DH9002" == "DH9002"`, `"DH9003" == "DH9003"`, `"DH9004" == "DH9004"`, `"DH9005" == "DH9005"`.
4. Mọi vị trí đều khớp → trả về `True`. Cả `ours` và `carrier` ban đầu không bị thay đổi.

**Mã giả:**

```text
HÀM same_orders_v2(ours, carrier):
    NẾU độ_dài(ours) != độ_dài(carrier):
        TRẢ VỀ False

    sorted_ours = sắp_xếp_tăng_dần([normalize_code(code) VỚI MỖI code TRONG ours])
    sorted_carrier = sắp_xếp_tăng_dần([normalize_code(code) VỚI MỖI code TRONG carrier])

    VỚI index TỪ 0 ĐẾN độ_dài(sorted_ours) - 1:
        NẾU sorted_ours[index] != sorted_carrier[index]:
            TRẢ VỀ False

    TRẢ VỀ True
```

## 4. Đo thời gian bằng timeit

Dữ liệu đo: mỗi kích thước `n`, tạo `ours = ["DH000000", ..., f"DH{n-1:06d}"]` và `carrier` chứa đúng các mã đó nhưng xen kẽ viết thường + khoảng trắng hai đầu rồi xáo trộn ngẫu nhiên bằng `random.Random(42).shuffle(carrier)` (hai bên khớp hoàn toàn nhưng khác thứ tự — trường hợp xấu nhất vì cả hai giải pháp đều phải xử lý hết toàn bộ `n` phần tử). Thời gian trong bảng là thời gian trung bình cho 1 lần gọi hàm đo bằng `timeit.timeit`.

| n | Giải pháp 1 (giây) | Giải pháp 2 (giây) |
|---|---|---|
| 1.000 | 0.159192 (TB 3 lần) | 0.000300 (TB 50 lần) |
| 2.000 | 0.694743 (TB 3 lần) | 0.000826 (TB 50 lần) |
| 4.000 | 3.532793 (1 lần) | 0.002057 (TB 50 lần) |

*Kiểm chứng thêm ở quy mô thực tế ngày sale (`n = 50.000` đơn mỗi bên):*
- Giải pháp 2 (`same_orders_v2`): **0.034082 giây** (TB 5 lần); `reconcile_message`: **0.035359 giây** (TB 5 lần) — nhanh hơn giới hạn 3 giây gần 85 lần.
- Giải pháp 1 (`same_orders_v1`): ngoại suy theo $O(n^2)$ từ mốc `n = 4.000`: $3,53 \times (50.000 / 4.000)^2 \approx 552$ giây (~9,2 phút), vượt xa giới hạn 3 giây.

**Phiên bản Python và máy đo:**
- Python: `3.14.5` (64-bit, `[MSC v.1944 64 bit (AMD64)]`)
- Hệ điều hành: Windows 11 64-bit (`Windows-11-10.0.26300-SP0`)
- CPU: `Intel(R) Core(TM) Ultra 5 125H` (18 luồng logic)

## 5. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Thời gian (Big-O) | $O(n^2)$ trong trường hợp xấu nhất (mỗi phần tử duyệt toàn bộ cả hai danh sách). | $O(n \log n)$ (chuẩn hóa $O(n)$ + sắp xếp Timsort $O(n \log n)$ + so sánh $O(n)$). |
| Bộ nhớ phụ (Big-O) | $O(1)$ — chỉ dùng vài biến đếm, không tạo danh sách phụ. | $O(n)$ — tạo 2 danh sách bản sao đã chuẩn hóa và bộ nhớ tạm của thuật toán sắp xếp. |
| Kết quả đo | Tăng rất nhanh theo bình phương: `0,159s` (`1.000`) → `0,695s` (`2.000`) → `3,533s` (`4.000`). Mới `4.000` đơn đã quá 3 giây; `50.000` đơn ước tính ~552 giây. | Tăng rất chậm: `0,00030s` (`1.000`) → `0,00083s` (`2.000`) → `0,00206s` (`4.000`) → `0,034s` (`50.000`). Nhanh hơn Giải pháp 1 khoảng **1.717 lần** ở `n = 4.000`. |
| Dễ đọc, dễ bảo trì | Dễ hiểu vì bám sát định nghĩa đếm tần suất, nhưng vòng lặp lồng nhau làm mã dài hơn và lặp lại lời gọi `normalize_code` tới $2n^2$ lần. | Rất ngắn gọn, cấu trúc 3 bước tách bạch rõ ràng (kiểm tra độ dài → chuẩn hóa và sắp xếp → so sánh song song), dễ đọc và dễ bảo trì. |
| Phù hợp với bối cảnh | Không phù hợp: không thể hoàn thành đối soát 50.000 đơn trong 3 giây để kịp thanh toán trước 23 giờ. | Rất phù hợp: đối soát 50.000 đơn chỉ mất ~0,035 giây (còn dư biên độ lớn cho tăng trưởng số đơn ngày sale), bộ nhớ phụ cho 50.000 chuỗi mã đơn chỉ vài MB và hoàn toàn không sửa danh sách gốc. |

**Giải pháp được chọn và lý do:**
Chọn **Giải pháp 2 (`same_orders_v2`)** cho hàm `reconcile_message`.
Dựa trên bảng so sánh 5 tiêu chí:
1. **Đáp ứng yêu cầu thời gian thực tế:** Nghiệp vụ yêu cầu đối soát 50.000 đơn mỗi bên trong tối đa 3 giây. Giải pháp 1 có độ phức tạp $O(n^2)$, mới 4.000 đơn đã mất 3,53 giây (và ước tính hơn 9 phút cho 50.000 đơn), không thể dùng trong thực tế. Giải pháp 2 đạt $O(n \log n)$ và chạy thực tế 50.000 đơn chỉ mất ~0,035 giây.
2. **Đánh đổi bộ nhớ hợp lý:** Tuy Giải pháp 2 tốn $O(n)$ bộ nhớ phụ so với $O(1)$ của Giải pháp 1, nhưng với 50.000 chuỗi mã đơn ngắn (mỗi mã vài ký tự), lượng RAM tiêu thụ chỉ khoảng vài megabyte — hoàn toàn không đáng kể trên máy chủ hiện đại so với lợi ích giảm thời gian chạy hàng nghìn lần.
3. **Đảm bảo ràng buộc kỹ thuật và dễ bảo trì:** Giải pháp 2 không dùng `set`, `dict` hay `collections`, không làm thay đổi hai danh sách đầu vào (vì thao tác trên bản sao mới), và mã nguồn ngắn gọn, rõ ràng, dễ kiểm thử cũng như bảo trì.

## 6. Chạy tay

Chạy tay hai giải pháp trên dữ liệu **Bẫy 2**:
- `ours = ["DH9001", "DH9001", "DH9002"]`
- `carrier = ["DH9001", "DH9002", "DH9002"]`

| Bước | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| 1 | Kiểm tra độ dài: `len(ours) = 3`, `len(carrier) = 3` → bằng nhau, tiếp tục. | Kiểm tra độ dài: `len(ours) = 3`, `len(carrier) = 3` → bằng nhau, tiếp tục. |
| 2 | Lấy phần tử đầu tiên của `ours`: `raw_code = "DH9001"`, chuẩn hóa thành `target_code = "DH9001"`. | Chuẩn hóa và sắp xếp hai danh sách bản sao: `sorted_ours = ["DH9001", "DH9001", "DH9002"]`, `sorted_carrier = ["DH9001", "DH9002", "DH9002"]`. |
| 3 | Duyệt `ours` đếm `"DH9001"`: vị trí 0 (`"DH9001"`, khớp), vị trí 1 (`"DH9001"`, khớp), vị trí 2 (`"DH9002"`, không khớp) → `count_ours = 2`. | Duyệt `index = 0`: so sánh `sorted_ours[0]` và `sorted_carrier[0]` (`"DH9001" == "DH9001"`) → khớp, tiếp tục. |
| 4 | Duyệt `carrier` đếm `"DH9001"`: vị trí 0 (`"DH9001"`, khớp), vị trí 1 (`"DH9002"`, không khớp), vị trí 2 (`"DH9002"`, không khớp) → `count_carrier = 1`. | Duyệt `index = 1`: so sánh `sorted_ours[1]` và `sorted_carrier[1]` (`"DH9001" != "DH9002"`) → lệch → **trả về `False`** và kết thúc. |
| 5 | So sánh `count_ours != count_carrier` (`2 != 1`) → lệch → **trả về `False`** và kết thúc. | *(Đã kết thúc ở Bước 4)*. |

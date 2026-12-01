"""Đối soát danh sách đơn giữa hệ thống Shopee và đơn vị vận chuyển."""


def normalize_code(code):
    """Có sẵn: chuẩn hóa mã đơn (bỏ khoảng trắng hai đầu, chữ hoa)."""
    return code.strip().upper()


def same_orders_v1(ours, carrier):
    """Giải pháp 1: Đếm số lần xuất hiện của từng mã ở hai danh sách.

    Ý tưởng:
        Kiểm tra số lượng đơn trước; nếu khác nhau thì trả về False ngay.
        Với mỗi mã trong `ours`, chuẩn hóa rồi đếm số lần mã đó xuất hiện
        trong `ours` và trong `carrier` (sau khi chuẩn hóa). Nếu có bất kỳ
        mã nào khác số lần xuất hiện thì hai danh sách không khớp.
        Không tạo bản sao danh sách và không sửa dữ liệu đầu vào.

    Độ phức tạp:
        - Thời gian: O(n^2) trong trường hợp xấu nhất (hai danh sách khớp).
        - Bộ nhớ phụ: O(1).
    """
    if len(ours) != len(carrier):
        return False

    for raw_code in ours:
        target_code = normalize_code(raw_code)

        count_ours = 0
        for item in ours:
            if normalize_code(item) == target_code:
                count_ours += 1

        count_carrier = 0
        for item in carrier:
            if normalize_code(item) == target_code:
                count_carrier += 1

        if count_ours != count_carrier:
            return False

    return True


def same_orders_v2(ours, carrier):
    """Giải pháp 2: Chuẩn hóa, sắp xếp hai danh sách rồi so sánh từng cặp.

    Ý tưởng:
        Kiểm tra số lượng đơn trước; nếu khác nhau thì trả về False ngay.
        Tạo hai danh sách mới chứa các mã đã chuẩn hóa từ `ours` và `carrier`,
        sắp xếp cả hai theo thứ tự tăng dần (không làm thay đổi danh sách gốc),
        sau đó duyệt so sánh từng phần tử ở cùng chỉ số. Nếu mọi vị trí đều
        bằng nhau thì hai danh sách khớp.

    Độ phức tạp:
        - Thời gian: O(n log n) do bước sắp xếp (chuẩn hóa và so sánh tốn O(n)).
        - Bộ nhớ phụ: O(n) để lưu hai danh sách bản sao đã chuẩn hóa.
    """
    if len(ours) != len(carrier):
        return False

    sorted_ours = sorted(normalize_code(code) for code in ours)
    sorted_carrier = sorted(normalize_code(code) for code in carrier)

    for index in range(len(sorted_ours)):
        if sorted_ours[index] != sorted_carrier[index]:
            return False

    return True


def reconcile_message(ours, carrier):
    """Trả về thông báo đối soát đơn hàng, sử dụng Giải pháp 2 (O(n log n)).

    Ý tưởng:
        Kiểm tra số đơn của hai bên trước để phát hiện lệch số lượng ngay
        trong O(1), xử lý trường hợp cả hai danh sách rỗng, sau đó gọi
        `same_orders_v2` để đối soát mã đơn đạt yêu cầu dưới 3 giây với
        50.000 đơn mỗi bên.

    Độ phức tạp:
        - Thời gian: O(1) nếu khác số đơn hoặc rỗng; O(n log n) khi đối soát mã.
        - Bộ nhớ phụ: O(1) nếu khác số đơn hoặc rỗng; O(n) khi đối soát mã.
    """
    ours_count = len(ours)
    carrier_count = len(carrier)

    if ours_count != carrier_count:
        return f"Lệch: số đơn khác nhau ({ours_count} và {carrier_count})."

    if ours_count == 0:
        return "Chưa có đơn để đối soát."

    if same_orders_v2(ours, carrier):
        return f"Khớp {ours_count} đơn."

    return "Lệch: có mã đơn không khớp."


if __name__ == "__main__":
    ours = ["DH9001", "DH9002", "DH9003", "DH9004", "DH9005"]
    carrier = ["DH9003", " dh9001", "DH9005", "DH9002", "DH9004 "]
    print("Ngày 11/11:", same_orders_v1(ours, carrier), same_orders_v2(ours, carrier), "|", reconcile_message(ours, carrier))
    print("Thiếu một đơn:", reconcile_message(ours, carrier[:4]))
    twice = ["DH9001", "DH9001", "DH9002"]
    print("Trùng số lần khác nhau:", same_orders_v1(twice, ["DH9001", "DH9002", "DH9002"]), same_orders_v2(twice, ["DH9001", "DH9002", "DH9002"]))
    print("Sai một mã:", reconcile_message(ours, ["DH9003", "DH9001", "DH9005", "DH9002", "DH9006"]))
    print("Hai bên chưa có đơn:", reconcile_message([], []))
    print("List của đơn vị vận chuyển giữ nguyên:", carrier)

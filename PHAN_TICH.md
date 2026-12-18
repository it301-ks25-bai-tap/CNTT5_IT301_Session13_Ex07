# Phân tích lỗi: gom chuyến theo quận

## 1. Chạy tay kịch bản (mã hiện tại)

| Chuyến | `groups` sau chuyến (với mã lỗi) |
|---|---|
| `("CX101", "Ba Đình")` | `Ba Đình`, `Cầu Giấy`, `Hai Bà Trưng` cùng trỏ tới `['CX101']` |
| `("CX102", "Cầu Giấy")` | Cả 3 quận cùng thành `['CX101', 'CX102']` |
| `("CX103", "Ba Đình")` | Cả 3 quận cùng thành `['CX101', 'CX102', 'CX103']` |
| `("CX104", "Long Biên")` | 3 quận vẫn là `['CX101', 'CX102', 'CX103']`; `Khác` = `['CX104']` |
| `("CX105", "Cầu Giấy")` | Cả 3 quận cùng thành `['CX101', 'CX102', 'CX103', 'CX105']`; `Khác` = `['CX104']` |
| `("CX106", "Ba Đình")` | Cả 3 quận cùng thành `['CX101', 'CX102', 'CX103', 'CX105', 'CX106']`; `Khác` = `['CX104']` |
| `("CX107", "Gia Lâm")` | Cả 3 quận vẫn dùng chung `['CX101', 'CX102', 'CX103', 'CX105', 'CX106']`; `Khác` bị ghi đè thành `['CX107']` |

- **Số đối tượng `list` khác nhau trong `groups` (mã lỗi):** Chỉ có **2 đối tượng `list`**. Ba khóa `"Ba Đình"`, `"Cầu Giấy"`, `"Hai Bà Trưng"` có cùng `id(groups[d])` (cùng một `list`), còn `"Khác"` trỏ tới một `list` thứ 2 vừa tạo ở chuyến cuối.

## 2. Vì sao các quận dùng chung list

- `dict.fromkeys(districts, [])` chỉ đánh giá biểu thức `[]` **một lần duy nhất** để tạo một đối tượng `list` rồi gán cùng tham chiếu đó cho mọi khóa trong `districts`. Do `list` là kiểu khả biến (mutable), khi gọi `.append(code)` qua một quận bất kỳ thì tất cả các quận khác đều thấy thay đổi.
- **Cách khởi tạo đúng (mỗi quận một `list` riêng):**
  ```python
  groups = {district: [] for district in districts}
  ```

## 3. Lỗi của khóa "Khác"

- Dòng `groups["Khác"] = [code]` tạo mới và **ghi đè** giá trị của `"Khác"` mỗi lần gặp quận ngoài danh sách, nên chỉ còn chuyến cuối (`'CX107'`).
- **Cách sửa:**
  - Cách 1 (`setdefault`): `groups.setdefault("Khác", []).append(code)`
  - Cách 2 (`if`):
    ```python
    if "Khác" not in groups:
        groups["Khác"] = []
    groups["Khác"].append(code)
    ```
- **Độ phức tạp:** Cả hai cách đều mất **$O(1)$ trung bình** cho mỗi lần cập nhật vì đều là tra cứu/gán trên `dict` (bảng băm) và `append` vào cuối `list`.

## 4. `max(groups, key=len)` so sánh gì

- Khi truyền `dict` vào `max(groups, key=len)`, Python duyệt qua các **khóa (tên quận, kiểu `str`)** và gọi `len(tên_quận)`, tức là so sánh **độ dài tên quận** chứ không phải số lượng chuyến trong `groups[tên_quận]`.
- Trong kịch bản: `"Hai Bà Trưng"` dài `12` ký tự (`"Cầu Giấy"` = `8`, `"Ba Đình"` = `7`, `"Khác"` = `4`), nên `max` trả về `"Hai Bà Trưng"` dù quận này có `0` chuyến.
- **Viết lại `busiest` bằng một vòng lặp:**
  ```python
  def busiest(groups):
      if not groups:
          return None
      best_district = None
      best_count = -1
      for district, codes in groups.items():
          if len(codes) > best_count:
              best_count = len(codes)
              best_district = district
      return best_district
  ```

## 5. Quy tắc khi bằng nhau

- Nếu đổi `>` thành `>=` trong `busiest`, khi có hai quận bằng số chuyến lớn nhất, quận đứng **sau** sẽ ghi đè quận đứng trước và được chọn.
- Đặc tả cần quy tắc rõ cho trường hợp bằng nhau để kết quả luôn **xác định (deterministic)** và thống nhất giữa mọi cài đặt, giúp kiểm thử tự động và nghiệp vụ điều phối xe nhất quán.

## 6. Độ phức tạp

- Với `n` chuyến và `k` quận theo dõi:
  - Khởi tạo `{district: [] for district in districts}`: **$O(k)$** thời gian và bộ nhớ.
  - Duyệt `n` chuyến, mỗi chuyến kiểm tra `district in groups` ($O(1)$ trung bình) và `append` ($O(1)$ khấu hao): **$O(n)$** thời gian.
  - Tổng `group_by_district`: **$O(n + k)$** thời gian và **$O(n + k)$** bộ nhớ phụ.
- Kiểm tra `district in groups` tốn **$O(1)$ trung bình** nhờ bảng băm của `dict`. Nếu kiểm tra `district in districts` (`list`), mỗi chuyến mất $O(k)$ để duyệt tuyến tính, đẩy tổng thời gian thành **$O(n \cdot k)$**.

## 7. Thứ tự khóa

- Từ Python 3.7+, `dict` bảo toàn **thứ tự chèn khóa**.
- Các khóa trong `districts` được chèn trước theo đúng thứ tự truyền vào; khóa `"Khác"` chỉ được chèn sau đó khi gặp chuyến ngoài `districts` đầu tiên, nên `"Khác"` **luôn đứng sau cùng** mà không cần sắp xếp lại.

## 8. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Sau khi sửa |
|---|---|---|
| Không có chuyến: `trips=[]`, `districts=["Ba Đình", "Cầu Giấy"]` | `{'Ba Đình': [], 'Cầu Giấy': []}`, `busiest` -> `'Ba Đình'` | Đạt (`{'Ba Đình': [], 'Cầu Giấy': []}`, `'Ba Đình'`) |
| Mọi chuyến ngoài danh sách: `[("C1", "Đống Đa"), ("C2", "Tây Hồ")]`, `districts=["Ba Đình"]` | `{'Ba Đình': [], 'Khác': ['C1', 'C2']}`, `busiest` -> `'Khác'` | Đạt (`{'Ba Đình': [], 'Khác': ['C1', 'C2']}`, `'Khác'`) |
| Danh sách quận rỗng: `trips=[]`, `districts=[]` | `{}`, `busiest` -> `None` | Đạt (`{}`, `None`) |
| Hai quận bằng số chuyến: `{'Tây Hồ': ['A'], 'Hoàn Kiếm': ['B'], 'Bắc Từ Liêm': []}` | `busiest` -> `'Tây Hồ'` (đứng trước) | Đạt (`'Tây Hồ'`) |
| Tên dài nhất nhưng ít chuyến nhất: `[("C1", "Ba Đình"), ("C2", "Ba Đình")]`, `districts=["Ba Đình", "Hai Bà Trưng"]` | `busiest` -> `'Ba Đình'` | Đạt (`'Ba Đình'`) |

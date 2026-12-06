# Phân tích: hàng chờ đơn của bếp trung tâm GrabFood

Hàng chờ vòng (circular queue): vùng lưu trữ `_data` cấp sẵn đúng `capacity` ô, không đổi kích thước. Gọi n là số đơn đang chờ, C là `capacity`.

## 1. Input / Output của từng phương thức

| Phương thức | Input | Output trường hợp thường | Các bẫy |
|---|---|---|---|
| `KitchenQueue(capacity)` | `capacity`: int | Hàng rỗng, `_data` gồm `capacity` ô `None` | `capacity` không phải số nguyên dương (0, âm, `2.5`, `"5"`, `None`, `True`): `ValueError("Sức chứa phải là số nguyên dương")` |
| `enqueue(code)` | `code`: mã đơn (str) | `True`, đơn vào cuối hàng | Hàng đầy: `False`, hàng giữ nguyên. Chỗ trống ở đầu vùng thì dùng chỗ đó (bẫy 2) |
| `dequeue()` | không có | Mã đơn đứng đầu, đơn bị xóa khỏi hàng, ô trong `_data` về `None` | Hàng rỗng: `None` |
| `peek()` | không có | Đơn đứng đầu, không xóa | Hàng rỗng: `None` |
| `size()` | không có | Số đơn đang chờ (int) | |
| `is_full()` | không có | `True` nếu `size == capacity` | |
| `to_list()` | không có | List các đơn từ đầu tới cuối hàng (đúng thứ tự nấu) | Hàng rỗng: `[]`. Hàng đang "vòng" qua cuối vùng vẫn đúng thứ tự |

## 2. Thiết kế: cần lưu thêm gì?

Ngoài `_data`, chỉ cần **hai số nguyên**:

- `_head`: ô của đơn đứng đầu hàng.
- `_size`: số đơn đang chờ.

Từ hai số này suy ra mọi thứ: ô của đơn thứ i trong hàng là `(_head + i) % C`, và ô của đơn cuối là `(_head + _size - 1) % C`. Không dồn phần tử nào, vì lấy đơn chỉ là dời `_head` sang ô kế tiếp.

**Công thức:**

- Ô ghi đơn mới: `tail = (_head + _size) % capacity`.
- Sau khi lấy đơn đầu hàng: `_head = (_head + 1) % capacity`, rồi `_size -= 1` (và đặt ô vừa lấy về `None`).

**"Quay về đầu vùng" khi chạm ô cuối:** phép `% capacity` đưa chỉ số `capacity` (ô thứ C, vượt ô cuối C - 1) về 0. Ví dụ `capacity = 3`: ô cuối là 2, `(2 + 1) % 3 = 0`, nên đơn tiếp theo quay lại ô 0, đúng chỗ trống mà các đơn đã nấu để lại ở đầu vùng.

### Vùng lưu trữ 3 ô qua từng bước của bẫy 2

Hàng 3 chỗ đã đầy, lấy 2 đơn, thêm 2 đơn mới (`_head` và `_size` ghi bên cạnh):

| Bước | Thao tác | `_data` (ô 0, 1, 2) | `_head` | `_size` | Ghi chú |
|---|---|---|---|---|---|
| 0 | Hàng rỗng | `[_, _, _]` | 0 | 0 | |
| 1 | `enqueue(A)` | `[A, _, _]` | 0 | 1 | tail = (0 + 0) % 3 = 0 |
| 2 | `enqueue(B)` | `[A, B, _]` | 0 | 2 | tail = (0 + 1) % 3 = 1 |
| 3 | `enqueue(C)` | `[A, B, C]` | 0 | 3 | tail = (0 + 2) % 3 = 2, hàng đầy |
| 4 | `dequeue()` trả `A` | `[_, B, C]` | 1 | 2 | ô 0 về `None`, head = 1 |
| 5 | `dequeue()` trả `B` | `[_, _, C]` | 2 | 1 | ô 1 về `None`, head = 2 |
| 6 | `enqueue(D)` | `[D, _, C]` | 2 | 2 | tail = (2 + 1) % 3 = **0**, dùng chỗ trống ở đầu vùng |
| 7 | `enqueue(E)` | `[D, E, C]` | 2 | 3 | tail = (2 + 2) % 3 = **1**, hàng đầy |

Thứ tự thật của hàng ở bước 7: bắt đầu từ ô `_head = 2`, rồi `(2 + 1) % 3 = 0`, rồi `(2 + 2) % 3 = 1`, tức **`[C, D, E]`**: đơn cũ trước, đơn mới sau, dù trong `_data` chúng nằm là `[D, E, C]`.

## 3. So sánh với bản cũ `list` và `pop(0)`

`pop(0)` trên list n phần tử phải dịch n - 1 tham chiếu lên một ô. Trong kịch bản của đề (200.000 đơn, hàng giữ 40 đơn chờ, tức mỗi lần lấy hàng đang có 41 đơn):

| | Số tham chiếu phải dịch khi lấy 199.960 đơn |
|---|---|
| Bản cũ `list.pop(0)` | 199.960 × 40 = **7.998.400** (tối đa 200.000 × 49 = 9.800.000 nếu hàng luôn đầy 50) |
| Hàng chờ vòng | **0** (chỉ đổi `_head`) |

**Số đo thời gian (Python 3.13.18), cần ghi trung thực:**

| Tình huống | `list.pop(0)` | Hàng chờ vòng (`dequeue`) |
|---|---|---|
| Kịch bản của đề, 200.000 đơn, hàng khoảng 40 đơn (tổng thời gian) | 16,4 ms | 65,0 ms |
| Hàng 10.000 đơn (mỗi lần lấy) | 1,7 µs | 0,22 µs |
| Hàng 100.000 đơn (mỗi lần lấy) | 18,1 µs | 0,26 µs |

- Với hàng chỉ 40 đến 50 đơn, `pop(0)` trong thực tế **nhanh hơn** hàng chờ vòng ở máy mình, vì `pop(0)` là một lệnh sao chép bộ nhớ viết bằng C chạy cực nhanh trên 40 ô, trong khi `enqueue` và `dequeue` của mình là mã Python thuần có thêm vài phép tính mỗi lần gọi. Cả hai đều xong 200.000 đơn trong chưa đến 0,1 giây.
- Lợi thế thật sự của hàng chờ vòng nằm ở **độ tăng theo độ dài hàng**: `pop(0)` chậm tăng tuyến tính (hàng lớn gấp 10 lần thì mỗi lần lấy lâu gấp khoảng 10 lần: 1,7 lên 18,1 µs), còn `dequeue` gần như không đổi (0,22 và 0,26 µs). Đây là đúng yêu cầu "mỗi thao tác tốn thời gian như nhau dù hàng đã có bao nhiêu đơn".
- Bản list còn **`append` làm vùng lưu trữ tự lớn dần** (cấp thêm bộ nhớ), trái yêu cầu thiết bị chỉ có đúng `capacity` chỗ và không được cấp thêm; hàng chờ vòng thì cố định `capacity` ô từ đầu đến cuối.

## 4. Nếu sau này cho phép hàng tự mở rộng khi đầy

Khi hàng đầy mà `_head` không nằm ở ô 0, **không được chép nguyên vùng cũ sang vùng mới theo thứ tự ô** (từ ô 0 đến ô cuối). Ví dụ vùng sau bước 7 ở trên là `[D, E, C]` với `_head = 2`; chép nguyên sang vùng 6 ô được `[D, E, C, _, _, _]`, và thứ tự hàng đọc từ ô 2 sẽ thành `C, _, _`: sai và mất liên kết với D, E.

Cách đúng: chép theo **thứ tự của hàng**, từ đơn đầu hàng:

```
new_data = [None] * (2 * capacity)
for i in range(size):
    new_data[i] = old_data[(head + i) % capacity]   # đơn thứ i của hàng -> ô i của vùng mới
head = 0                                             # đơn đầu hàng giờ nằm ở ô 0
capacity = 2 * capacity
```

Với ví dụ trên: `new_data = [C, D, E, _, _, _]`, `head = 0`, `size = 3`. Mọi công thức `% capacity` vẫn đúng sau khi đổi `capacity` mới vì `head` đã về 0. Chi phí mở rộng là O(n), nhưng chỉ xảy ra khi đầy và gấp đôi, nên trung bình mỗi `enqueue` vẫn O(1) (giống mảng động).

## 5. Bộ dữ liệu thử

Kết quả mong đợi tính tay trước khi chạy; kết quả chạy thật lấy từ chương trình (và có trong `test_hang_cho_vong.py`).

| # | Bẫy | Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|---|---|
| 1 | 1 | Hàng 2 chỗ: `enqueue` A, B, C | `[True, True, False]`, hàng `['A','B']` | `[True, True, False]`, `['A','B']` ✔ |
| 2 | 1 | Hàng rỗng: `dequeue()`, `peek()` | `None`, `None` | `None`, `None` ✔ |
| 3 | 2 | Hàng 3 chỗ đầy A, B, C; lấy 2; thêm D, E | lấy `A`, `B`; thêm `True`, `True`; `to_list() == ['C','D','E']`; `_data == ['D','E','C']` | giống mong đợi ✔ |
| 4 | 3 | Hàng 1 chỗ, lặp 3 lần: `enqueue(X)`, `enqueue("thừa")`, `dequeue()`, `dequeue()` | mỗi lần: `True`, `False`, `X`, `None` | giống mong đợi cả 3 lần ✔ |
| 5 | 4 | Hàng 3 chỗ, thêm A, B, C, lấy 2, thêm D, rồi lấy hết | `_data == [None, None, None]` | `[None, None, None]` ✔ |
| 6 | 5 | 200.000 lượt thêm và lấy (hàng 50 chỗ, giữ 40 đơn) | đã nấu 199.960, đang chờ 40, đầu hàng `GF199960`, xong dưới 1 giây | đúng 3 số trên; thời gian 65 ms ✔ |
| 7 | 2.1 | `KitchenQueue(0)`, `(-1)`, `(2.5)`, `("5")` | `ValueError("Sức chứa phải là số nguyên dương")` | cả 4 trường hợp ra đúng thông báo ✔ |

Thêm: `test_hang_cho_vong.py` còn so sánh `KitchenQueue` với `collections.deque` trên 5 sức chứa (1, 2, 3, 7, 50), mỗi sức chứa 3.000 thao tác ngẫu nhiên, và quét mã nguồn để chắc không dùng `pop`, `insert`, `append`, `remove`, `del` trên `_data` (`deque` chỉ dùng trong test để đối chiếu).

## 6. Độ phức tạp

| Thao tác | Thời gian | Ghi chú |
|---|---|---|
| `enqueue` | O(1) | Một phép `%` và một phép gán |
| `dequeue` | O(1) | Không dồn phần tử |
| `peek` | O(1) | |
| `size` | O(1) | |
| `is_full` | O(1) | |
| `to_list` | O(n), n ≤ capacity | Phải đọc từng đơn đang chờ |

**Bộ nhớ:** vùng lưu trữ cố định O(capacity), cộng hai số nguyên `_head` và `_size`; bộ nhớ phụ mỗi thao tác là O(1) (riêng `to_list` tạo list kết quả O(n)). Bộ nhớ **không bao giờ tăng** theo số đơn đi qua hàng: 200.000 đơn vẫn chỉ dùng 50 ô.

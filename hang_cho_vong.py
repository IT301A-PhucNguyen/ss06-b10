"""Hàng chờ đơn của bếp trung tâm GrabFood: hàng chờ vòng (circular queue) trên vùng lưu trữ cố định."""
import time


class KitchenQueue:
    # Hàng chờ đơn: vào trước ra trước (FIFO), bộ nhớ cấp sẵn đúng `capacity` ô, không cấp thêm.
    # Không dồn phần tử: thay vào đó nhớ ô của đơn đầu hàng (_head) và số đơn đang chờ (_size),
    # đơn mới ghi vào ô (_head + _size) % capacity; chạm ô cuối thì quay về ô 0.
    # Nhờ vậy mọi thao tác thêm hoặc lấy đều O(1), không chậm dần dù hàng đã có bao nhiêu đơn.
    def __init__(self, capacity):
        # bool là kiểu con của int (True == 1) nên phải loại riêng
        if not isinstance(capacity, int) or isinstance(capacity, bool) or capacity <= 0:
            raise ValueError("Sức chứa phải là số nguyên dương")
        self._capacity = capacity
        self._data = [None] * capacity   # vùng lưu trữ cố định, không bao giờ đổi kích thước
        self._head = 0                   # ô của đơn đứng đầu hàng
        self._size = 0                   # số đơn đang chờ

    def enqueue(self, code):
        # Thêm đơn vào cuối hàng, trả True; hàng đầy trả False và hàng giữ nguyên. O(1)
        if self._size == self._capacity:
            return False
        tail = (self._head + self._size) % self._capacity   # ô trống đầu tiên sau đơn cuối, quay vòng bằng %
        self._data[tail] = code
        self._size += 1
        return True

    def dequeue(self):
        # Lấy và xóa đơn đứng đầu, trả mã đơn; hàng rỗng trả None. O(1)
        if self._size == 0:
            return None
        code = self._data[self._head]
        self._data[self._head] = None    # không giữ tham chiếu thừa tới đơn đã nấu
        self._head = (self._head + 1) % self._capacity       # đầu hàng sang ô kế tiếp, quay vòng bằng %
        self._size -= 1
        return code

    def peek(self):
        # Đơn đứng đầu (không xóa); hàng rỗng trả None. O(1)
        if self._size == 0:
            return None
        return self._data[self._head]

    def size(self):
        # Số đơn đang chờ. O(1)
        return self._size

    def is_full(self):
        # Hàng đã đầy chưa. O(1)
        return self._size == self._capacity

    def to_list(self):
        # List các đơn từ đầu tới cuối hàng (đúng thứ tự nấu), kể cả khi hàng đang "vòng" qua cuối vùng. O(size)
        return [self._data[(self._head + i) % self._capacity] for i in range(self._size)]


queue = KitchenQueue(3)
print("Thêm 4 đơn:", [queue.enqueue(code) for code in ("GF1", "GF2", "GF3", "GF4")])
cooked = queue.dequeue()
print("Nấu:", cooked, "| đầu hàng:", queue.peek(), "| hàng:", queue.to_list())
print("Thêm GF5:", queue.enqueue("GF5"), "| hàng:", queue.to_list(), "| đầy:", queue.is_full())
print("Nấu hết:", [queue.dequeue() for _ in range(4)], "| còn:", queue.size())

big_queue = KitchenQueue(50)
cooked_count = 0
start = time.perf_counter()
for order in range(200000):
    big_queue.enqueue(f"GF{order}")
    if big_queue.size() > 40:   # giữ khoảng 40 đơn đang chờ: cứ có đơn mới là nấu một đơn
        big_queue.dequeue()
        cooked_count += 1
print("200.000 đơn, đã nấu:", cooked_count, "| đang chờ:", big_queue.size(), "| đầu hàng:", big_queue.peek())

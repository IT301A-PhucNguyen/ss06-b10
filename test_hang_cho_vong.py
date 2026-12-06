"""8 test cho KitchenQueue (chạy: pytest -q)."""
import collections
import inspect
import random
import re
import time

import pytest

import hang_cho_vong
from hang_cho_vong import KitchenQueue


def test_suc_chua_phai_la_so_nguyen_duong():
    for bad in (0, -1, -50, 2.5, "5", None, True):
        with pytest.raises(ValueError, match="Sức chứa phải là số nguyên dương"):
            KitchenQueue(bad)
    assert KitchenQueue(1).size() == 0


def test_day_va_rong():
    queue = KitchenQueue(2)
    assert queue.dequeue() is None and queue.peek() is None and queue.to_list() == []
    assert queue.enqueue("A") is True and queue.enqueue("B") is True
    assert queue.is_full()
    assert queue.enqueue("C") is False               # đầy: từ chối, hàng giữ nguyên
    assert queue.to_list() == ["A", "B"] and queue.size() == 2


def test_dung_cho_trong_o_dau_vung():
    queue = KitchenQueue(3)
    for code in "ABC":
        queue.enqueue(code)
    assert queue.dequeue() == "A" and queue.dequeue() == "B"
    assert queue.enqueue("D") is True and queue.enqueue("E") is True
    assert queue.to_list() == ["C", "D", "E"]        # đơn cũ trước, đơn mới sau
    assert queue._data == ["D", "E", "C"]            # đơn mới nằm ở chỗ trống đầu vùng
    assert queue.is_full() and queue.enqueue("F") is False


def test_hang_mot_cho_xen_ke():
    queue = KitchenQueue(1)
    for round_number in range(50):
        assert queue.enqueue(round_number) is True
        assert queue.enqueue("thừa") is False
        assert queue.peek() == round_number and queue.is_full()
        assert queue.dequeue() == round_number
        assert queue.dequeue() is None and queue.size() == 0


def test_khong_giu_tham_chieu_thua():
    queue = KitchenQueue(3)
    for code in "ABC":
        queue.enqueue(code)
    queue.dequeue(); queue.dequeue()
    queue.enqueue("D")
    while queue.dequeue() is not None:
        pass
    assert queue._data == [None, None, None]


def test_peek_size_is_full_to_list_khong_doi_hang():
    queue = KitchenQueue(3)
    queue.enqueue("A"); queue.enqueue("B")
    before = list(queue._data)
    assert queue.peek() == "A" and queue.size() == 2 and not queue.is_full()
    assert queue.to_list() == ["A", "B"] and queue.to_list() is not queue.to_list()
    assert queue._data == before and queue.size() == 2


def test_giong_collections_deque_tren_nhieu_thao_tac_ngau_nhien():
    random.seed(5)
    for capacity in (1, 2, 3, 7, 50):
        queue, model = KitchenQueue(capacity), collections.deque()
        for step in range(3000):
            if random.random() < 0.55:
                accepted = queue.enqueue(step)
                assert accepted == (len(model) < capacity)
                if accepted:
                    model.append(step)
            else:
                assert queue.dequeue() == (model.popleft() if model else None)
            assert queue.to_list() == list(model) and queue.size() == len(model)
            assert queue.peek() == (model[0] if model else None)
            assert queue.is_full() == (len(model) == capacity)


def test_200000_luot_trong_1_giay_va_khong_dung_pop_insert_append_remove_del():
    source = inspect.getsource(KitchenQueue)
    code_only = "\n".join(line.split("#")[0] for line in source.splitlines())
    assert not re.search(r"_data\.(pop|insert|append|remove|extend|clear)\(|\bdel\b", code_only)
    queue = KitchenQueue(50)
    start = time.perf_counter()
    for order in range(200000):
        queue.enqueue(order)
        if queue.size() > 40:
            queue.dequeue()
    assert time.perf_counter() - start < 1
    assert queue.size() == 40 and queue.peek() == 199960 and len(queue._data) == 50

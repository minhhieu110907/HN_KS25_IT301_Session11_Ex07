# Phân tích và thiết kế: cáp treo Vinpearl

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1 (Xem hàng chờ)** | Không cần nhập thêm. | Danh sách vé cách nhau bởi `, ` và dòng `Đang chờ <k>/<sức chứa> khách` (thêm ` (đầy)` nếu đầy). | Hàng rỗng: in `(trống)` và `Đang chờ 0/<sức chứa> khách`. |
| **2 (Khách xếp hàng)** | `n_text` (`str`: số nguyên `1..10`). | `Đã cấp vé <vé>.` (1 khách) hoặc `Đã cấp vé <đầu> đến <cuối>.` ($\ge 2$ khách). | - Bẫy 2 (nhóm không vừa): `Lỗi: Hàng chờ chỉ còn <r> chỗ` (không thêm ai).<br>- Bẫy 5 (ngoài 1–10, chữ, rỗng): `Lỗi: Số khách phải từ 1 đến 10` |
| **3 (Cabin rời ga)** | Không cần nhập thêm. | `Cabin chở: <tối đa 6 vé>` (giữ đúng thứ tự FIFO). | Bẫy 5 (hàng trống): `Lỗi: Không có khách đang chờ` |
| **4 (Chọn giải pháp)** | `sub_choice` (`str`: `"1"` hoặc `"2"`). | `Đang dùng giải pháp <1/2>, giữ <k> khách.` (giữ nguyên khách và thứ tự, bẫy 3). | Menu phụ sai: `Lựa chọn không hợp lệ.` |
| **5 (Đo so sánh)** | Không cần nhập thêm. | Bảng 3 dòng ứng với $n = 20.000, 40.000, 80.000$: `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)`. | Bẫy 4: `QueueV2` chạy 100.000 chỗ (2 vòng) trong < 1 giây. |
| **6 (Thoát) & Menu chính** | `choice` (`str`: `"1"`..`"6"`). | Chọn `"6"`: `Cáp treo dừng hoạt động. Tạm biệt!` và thoát. | Nhập ngoài `"1"`..`"6"`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình

1. Khởi tạo `station = make_station()` (sức chứa 12, đã có 8 khách `CT0001`..`CT0008`, mặc định dùng `QueueV1`).
2. Vào vòng lặp `while True`:
   - In menu chính 6 lựa chọn qua `show_menu()`.
   - Đọc `choice = input("Chọn chức năng (1-6): ").strip()`.
   - `choice == "1"`: gọi `_view_menu(station)` in các vé đang chờ và sĩ số.
   - `choice == "2"`: gọi `_join_menu(station)` $\rightarrow$ `join(station, n_text)`, bắt `ValueError` in `Lỗi: <thông báo>`.
   - `choice == "3"`: gọi `_board_menu(station)` $\rightarrow$ `board(station)`, bắt `ValueError`.
   - `choice == "4"`: gọi `_switch_menu(station)` $\rightarrow$ chọn `1` (`QueueV1`) hoặc `2` (`QueueV2`), gọi `switch(station, cls)`.
   - `choice == "5"`: gọi `_benchmark_menu()` $\rightarrow$ chạy `benchmark((20000, 40000, 80000))`.
   - `choice == "6"`: in `Cáp treo dừng hoạt động. Tạm biệt!` và `break`.
   - Ngược lại: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.`.

## 3. Hai giải pháp

### Giải pháp 1 (`QueueV1` — List thường với `append` và `pop(0)`)

- **Ý tưởng**: Lưu các vé trong một list Python `_data = []`. Thêm cuối bằng `_data.append(value)`, lấy đầu bằng `_data.pop(0)`.
- **Sơ đồ vùng lưu trữ qua Bẫy 1** (`capacity = 3`, thêm `a, b, c`, lấy `a`, thêm `d`):
  - Thêm `a, b, c`: `_data = ['a', 'b', 'c']`
  - `dequeue()` $\rightarrow$ `'a'`: `_data = ['b', 'c']` (dịch `'b'`, `'c'` sang trái 1 ô)
  - `enqueue('d')`: `_data = ['b', 'c', 'd']`
- **Mã giả**:

```text
LỚP QueueV1:
    enqueue(v): nếu len(_data) >= capacity báo lỗi; _data.append(v)
    dequeue():  nếu _data rỗng báo lỗi; trả về _data.pop(0)
```

- **Số phần tử bị dời mỗi lần lấy**: Nếu hàng đang có $k$ phần tử, `pop(0)` phải dời **$k - 1$** tham chiếu sang trái ($O(n)$).

### Giải pháp 2 (`QueueV2` — Hàng chờ vòng cố định kích thước)

- **Ý tưởng**: Cấp phát một lần `_data = [None] * capacity` trong `__init__`, giữ thêm `_front = 0` và `_size = 0`. Khi thêm vào cuối dùng công thức `(self._front + self._size) % self.capacity`; khi lấy đầu dùng `self._front = (self._front + 1) % self.capacity` và đặt ô cũ về `None`.
- **Sơ đồ vùng lưu trữ qua Bẫy 1** (`capacity = 3`, thêm `a, b, c`, lấy `a`, thêm `d`):
  - Thêm `a, b, c`: `_data = ['a', 'b', 'c']`, `_front = 0`, `_size = 3`
  - `dequeue()` $\rightarrow$ `'a'`: `_data = [None, 'b', 'c']`, `_front = 1`, `_size = 2` (dịch **0** phần tử)
  - `enqueue('d')` (vào `(1 + 2) % 3 = 0`): `_data = ['d', 'b', 'c']`, `_front = 1`, `_size = 3`
- **Mã giả**:

```text
LỚP QueueV2:
    enqueue(v): nếu _size == capacity báo lỗi; rear = (_front + _size) % capacity; _data[rear] = v; _size += 1
    dequeue():  nếu _size == 0 báo lỗi; v = _data[_front]; _data[_front] = None; _front = (_front + 1) % capacity; _size -= 1; trả về v
```

- **Số phần tử bị dời mỗi lần lấy**: **0** phần tử ($O(1)$).

## 4. So sánh

| Tiêu chí | Giải pháp 1 (`QueueV1`) | Giải pháp 2 (`QueueV2`) |
|---|---|---|
| Tốc độ (Big-O, số đo) | `dequeue` tốn $O(n)$, `workload` tốn $O(n^2)$ (`80.000` chỗ mất **4734.5 ms**). | Mọi thao tác (trừ `items()`) đều $O(1)$, `workload` tốn $O(n)$ (`80.000` chỗ chỉ **44.5 ms**). |
| Bộ nhớ | $O(n)$ (list động thay đổi kích thước theo số khách hiện tại). | $O(\text{capacity})$ (cấp phát cố định 1 lần từ đầu). |
| Độ dễ đọc | Rất ngắn gọn, dễ hiểu. | Rõ ràng, chuẩn kỹ thuật vòng đệm (circular buffer). |
| Dễ bảo trì | Dễ sửa nhưng không đáp ứng được tải lớn. | Dễ bảo trì, ổn định trên mọi quy mô hàng chờ cố định. |
| Phù hợp ngày lễ | **Không phù hợp**: hàng chục nghìn chỗ làm hệ thống chậm hàng giây đến hàng chục giây. | **Rất phù hợp**: phản hồi tức thì, 100.000 chỗ chạy 2 vòng dưới 1 giây. |

Phiên bản Python, máy đo: Python 3.14.2 (AMD64, Windows), đo qua `cap_treo.benchmark((20000, 40000, 80000))`:

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 20.000 | 224.3 | 15.3 |
| 40.000 | 784.8 (x3.5) | 20.9 (x1.4) |
| 80.000 | 4734.5 (x6.0) | 44.5 (x2.1) |

**Lựa chọn và lý do:** Chọn **Giải pháp 2 (`QueueV2`)** cho hệ thống cáp treo Vinpearl vào ngày lễ. Thực nghiệm cho thấy Giải pháp 1 tăng theo bậc hai (tới **4.734,5 ms** ở `80.000` chỗ), trong khi Giải pháp 2 tăng tuyến tính và nhanh hơn hơn **100 lần** (`44.5 ms` ở `80.000` chỗ), không dời phần tử và không cấp phát lại vùng nhớ.

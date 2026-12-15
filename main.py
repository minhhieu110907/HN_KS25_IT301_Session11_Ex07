"""Chương trình menu dòng lệnh hàng chờ cáp treo Vinpearl. Chạy: python main.py"""
from cap_treo import QueueV1, QueueV2, make_station, join, board, switch, benchmark

SIZES = (20000, 40000, 80000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VINPEARL - CÁP TREO =====")
    print("1. Xem hàng chờ")
    print("2. Khách xếp hàng")
    print("3. Cabin rời ga")
    print("4. Chọn giải pháp hàng chờ")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def _view_menu(station):
    """Chức năng 1: hiển thị danh sách vé và trạng thái hàng chờ."""
    waiting = station.queue.items()
    if waiting:
        print(", ".join(waiting))
    else:
        print("(trống)")
    suffix = " (đầy)" if station.queue.is_full() else ""
    print(f"Đang chờ {station.queue.size()}/{station.queue.capacity} khách{suffix}")


def _join_menu(station):
    """Chức năng 2: tiếp nhận nhóm khách xếp hàng."""
    n_text = input("Số khách: ")
    try:
        tickets = join(station, n_text)
        if len(tickets) == 1:
            print(f"Đã cấp vé {tickets[0]}.")
        else:
            print(f"Đã cấp vé {tickets[0]} đến {tickets[-1]}.")
    except ValueError as err:
        print(f"Lỗi: {err}")


def _board_menu(station):
    """Chức năng 3: cabin rời ga chở tối đa 6 khách."""
    try:
        passengers = board(station)
        print(f"Cabin chở: {', '.join(passengers)}")
    except ValueError as err:
        print(f"Lỗi: {err}")


def _switch_menu(station):
    """Chức năng 4: chuyển đổi giữa giải pháp 1 và giải pháp 2."""
    print("1. Giải pháp 1  2. Giải pháp 2")
    sub_choice = input("Chọn giải pháp: ").strip()
    if sub_choice == "1":
        switch(station, QueueV1)
    elif sub_choice == "2":
        switch(station, QueueV2)
    else:
        print("Lựa chọn không hợp lệ.")
        return
    print(f"Đang dùng giải pháp {sub_choice}, giữ {station.queue.size()} khách.")


def _benchmark_menu():
    """Chức năng 5: đo so sánh hai giải pháp."""
    rows = benchmark(SIZES)
    print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
    for n, ms_v1, ms_v2 in rows:
        print(f"{n} | {ms_v1:.1f} | {ms_v2:.1f}")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-6; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    station = make_station()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-6): ").strip()
        if choice == "1":
            _view_menu(station)
        elif choice == "2":
            _join_menu(station)
        elif choice == "3":
            _board_menu(station)
        elif choice == "4":
            _switch_menu(station)
        elif choice == "5":
            _benchmark_menu()
        elif choice == "6":
            print("Cáp treo dừng hoạt động. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()

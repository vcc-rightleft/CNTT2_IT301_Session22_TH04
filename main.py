"""Chương trình menu dòng lệnh nhập lô mã đơn Ahamove. Chạy: python main.py"""
from nhap_lo import make_stock, normalize, parse_batch, first_duplicate, import_batch, position_of

BATCH_PROMPT = "Các mã (cách nhau bởi dấu phẩy): "


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== AHAMOVE - NHẬP LÔ MÃ ĐƠN =====")
    print("1. Xem các mã đã nhập")
    print("2. Kiểm tra lô")
    print("3. Nhập lô")
    print("4. Tra một mã")
    print("5. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>". Giữ tập known và từ điển positions song song với list stock."""
    stock = make_stock()
    known = set(stock)
    positions = {code: i for i, code in enumerate(stock, start=1)}

    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "1":
                for i, code in enumerate(stock, start=1):
                    print(f"{i}. {code}")
                print(f"Có {len(stock)} mã")
            elif choice == "2":
                codes = parse_batch(input(BATCH_PROMPT))
                duplicate = first_duplicate(codes)
                if duplicate is None:
                    print(f"Lô {len(codes)} mã: không có mã lặp")
                else:
                    first, repeat = duplicate
                    print(f"Lô {len(codes)} mã: mã thứ {repeat} lặp lại mã thứ {first} ({codes[first - 1]})")
            elif choice == "3":
                codes = parse_batch(input(BATCH_PROMPT))
                added, skipped = import_batch(stock, known, codes)
                # Chỉ lập vị trí cho phần vừa nối vào cuối danh sách.
                for index in range(len(stock) - added, len(stock)):
                    positions[stock[index]] = index + 1
                print(f"Đã nhập {added} mã, bỏ {len(skipped)} mã trùng")
                if skipped:
                    print("Mã bị bỏ:", ", ".join(skipped))
            elif choice == "4":
                text = input("Mã đơn: ")
                position = position_of(positions, text)
                if position is None:
                    print(f"Chưa có mã {normalize(text)}")
                else:
                    print(f"Mã {stock[position - 1]} ở vị trí {position}")
            elif choice == "5":
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as error:
            print("Lỗi:", error)
        except (EOFError, KeyboardInterrupt):
            print()
            break

    print(f"Hệ thống có {len(stock)} mã. Tạm biệt!")


if __name__ == "__main__":
    main()

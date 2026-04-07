from langchain_core.tools import tool
from src.data import FLIGHTS_DB, HOTELS_DB


def _fmt_price(amount: int) -> str:
    return f"{amount:,}đ".replace(",", ".")


@tool
def search_flights(origin: str, destination: str) -> str:
    """
    Tìm kiếm các chuyến bay giữa hai thành phố.
    - origin: thành phố khởi hành (VD: 'Hà Nội', 'Hồ Chí Minh')
    - destination: thành phố đến (VD: 'Đà Nẵng', 'Phú Quốc')
    """
    flights = FLIGHTS_DB.get((origin, destination))

    # Tự động thử chiều ngược lại
    if flights is None:
        flights = FLIGHTS_DB.get((destination, origin))
        if flights is not None:
            origin, destination = destination, origin

    if not flights:
        return f"Không tìm thấy chuyến bay từ {origin} đến {destination}."

    lines = [f"Chuyến bay từ {origin} → {destination} ({len(flights)} chuyến):"]
    for i, f in enumerate(flights, 1):
        lines.append(
            f"  {i}. {f['airline']} | {f['departure']} → {f['arrival']} "
            f"| {_fmt_price(f['price'])} | Hạng: {f['class']}"
        )
    return "\n".join(lines)


@tool
def search_hotels(city: str, max_price_per_night: int = 99_999_999) -> str:
    """
    Tìm kiếm khách sạn tại một thành phố, lọc theo giá tối đa mỗi đêm.
    - city: tên thành phố (VD: 'Đà Nẵng', 'Phú Quốc', 'Hồ Chí Minh')
    - max_price_per_night: giá tối đa mỗi đêm (VND), mặc định không giới hạn
    """
    all_hotels = HOTELS_DB.get(city)
    if all_hotels is None:
        return f"Không có dữ liệu khách sạn tại {city}."

    filtered = [h for h in all_hotels if h["price_per_night"] <= max_price_per_night]
    if not filtered:
        return (
            f"Không tìm thấy khách sạn tại {city} với giá dưới "
            f"{_fmt_price(max_price_per_night)}/đêm. Hãy thử tăng ngân sách."
        )

    filtered.sort(key=lambda h: h["rating"], reverse=True)
    lines = [f"Khách sạn tại {city} (giá ≤ {_fmt_price(max_price_per_night)}/đêm):"]
    for i, h in enumerate(filtered, 1):
        stars = "⭐" * h["stars"]
        lines.append(
            f"  {i}. {h['name']} {stars} | {_fmt_price(h['price_per_night'])}/đêm "
            f"| Khu vực: {h['area']} | Rating: {h['rating']}"
        )
    return "\n".join(lines)


@tool
def search_hotels_by_area(city: str, area: str) -> str:
    """
    Tìm kiếm khách sạn tại một khu vực cụ thể trong thành phố.
    - city: tên thành phố (VD: 'Đà Nẵng', 'Phú Quốc', 'Hồ Chí Minh')
    - area: tên khu vực (VD: 'Mỹ Khê', 'Sơn Trà', 'Bãi Dài', 'Quận 1', 'Thảo Điền')
    """
    all_hotels = HOTELS_DB.get(city)
    if all_hotels is None:
        return f"Không có dữ liệu khách sạn tại {city}."

    # So sánh không phân biệt hoa thường
    matched = [h for h in all_hotels if h["area"].lower() == area.lower()]
    if not matched:
        available = sorted({h["area"] for h in all_hotels})
        return (
            f"Không tìm thấy khách sạn tại khu vực '{area}' ở {city}.\n"
            f"Các khu vực có sẵn: {', '.join(available)}"
        )

    matched.sort(key=lambda h: h["rating"], reverse=True)
    lines = [f"Khách sạn tại {area}, {city} ({len(matched)} nơi):"]
    for i, h in enumerate(matched, 1):
        stars = "⭐" * h["stars"]
        lines.append(
            f"  {i}. {h['name']} {stars} | {_fmt_price(h['price_per_night'])}/đêm "
            f"| Rating: {h['rating']}"
        )
    return "\n".join(lines)


@tool
def calculate_budget(total_budget: int, expenses: str) -> str:
    """
    Tính toán ngân sách còn lại sau khi trừ các khoản chi phí.
    - total_budget: tổng ngân sách ban đầu (VND)
    - expenses: các khoản chi, định dạng 'tên:số_tiền' cách nhau bởi dấu phẩy
      VD: 'vé máy bay:890000,khách sạn:650000'
    """
    try:
        items: dict[str, int] = {}
        for part in expenses.split(","):
            part = part.strip()
            if not part:
                continue
            if ":" not in part:
                return f"Lỗi định dạng: '{part}' không đúng dạng 'tên:số_tiền'."
            name, amount_str = part.rsplit(":", 1)
            items[name.strip()] = int(amount_str.strip())

        total_spent = sum(items.values())
        remaining = total_budget - total_spent

        lines = ["Bảng chi phí:"]
        for name, amount in items.items():
            lines.append(f"  - {name}: {_fmt_price(amount)}")
        lines.append("  " + "-" * 30)
        lines.append(f"  Tổng chi:   {_fmt_price(total_spent)}")
        lines.append(f"  Ngân sách:  {_fmt_price(total_budget)}")

        if remaining >= 0:
            lines.append(f"  Còn lại:    {_fmt_price(remaining)}")
        else:
            lines.append(f"  Còn lại:    -{_fmt_price(abs(remaining))}")
            lines.append(f"  ⚠️  Vượt ngân sách {_fmt_price(abs(remaining))}! Cần điều chỉnh.")

        return "\n".join(lines)

    except ValueError as e:
        return f"Lỗi khi xử lý chi phí: {e}. Vui lòng kiểm tra định dạng 'tên:số_tiền'."

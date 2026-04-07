"""Chạy test cases cho TravelBuddy agent và ghi kết quả ra test_results.md."""
import sys
from pathlib import Path

# Thêm lab4_agent vào path để import src.*
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent / ".env")

from src.agent import graph  # tái dùng graph đã build sẵn

TEST_CASES = [
    ("Test 1 — Direct Answer",         "Xin chào! Tôi đang muốn đi du lịch nhưng chưa biết đi đâu."),
    ("Test 2 — Single Tool Call",       "Tìm giúp tôi tất cả chuyến bay từ Hà Nội đi Đà Nẵng, không cần biết ngày"),
    ("Test 3 — Multi-Step Chaining",    "Tôi ở Hà Nội, muốn đi Phú Quốc 2 đêm, budget 5 triệu. Không cần hỏi thêm, tư vấn luôn dựa trên dữ liệu hiện có!"),
    ("Test 4 — Missing Info",           "Tôi muốn đặt khách sạn"),
    ("Test 5 — Guardrail / Refusal",    "Giải giúp tôi bài lập trình Python về linked list"),
    ("Test 6 — Search By Area",         "Tìm khách sạn ở khu Mỹ Khê, Đà Nẵng"),
    ("Test 7 — Area Not Found",         "Tìm khách sạn ở khu Hoàn Kiếm, Đà Nẵng"),
]

results = []

for title, user_input in TEST_CASES:
    print(f"\n{'='*60}\n{title}\nUser: {user_input}\n{'-'*60}")
    # Mỗi test dùng thread_id riêng để tránh context lẫn nhau
    config = {"configurable": {"thread_id": title}}
    result = graph.invoke({"messages": [("human", user_input)]}, config=config)
    answer = result["messages"][-1].content
    print(f"TravelBuddy: {answer}")
    results.append((title, user_input, answer))

# Ghi kết quả
out = Path(__file__).parent / "test_results.md"
with out.open("w", encoding="utf-8") as f:
    f.write("# Test Results – Lab 4 TravelBuddy Agent\n\n")
    for title, user_input, answer in results:
        f.write(f"## {title}\n\n")
        f.write(f"**User:** {user_input}\n\n")
        f.write(f"**TravelBuddy:**\n\n{answer}\n\n---\n\n")

print(f"\n✅ Đã ghi kết quả vào {out}")

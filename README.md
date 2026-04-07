# TravelBuddy – Trợ lý Du lịch Thông minh

Agent tư vấn du lịch nội địa Việt Nam, xây dựng trên **LangGraph** + **GPT-4o-mini**. Agent tự động tra cứu chuyến bay, khách sạn và tính toán ngân sách dựa trên yêu cầu của người dùng.

## Cấu trúc dự án

```
lab4_agent/
├── src/
│   ├── agent.py          # LangGraph graph, agent node, chat loop CLI
│   ├── tools.py          # 3 tool: search_flights, search_hotels, calculate_budget
│   └── data.py           # Mock database flights & hotels
├── app.py                # Giao diện web Gradio
├── run_tests.py          # Chạy 5 test case tự động
├── test_api.py           # Kiểm tra kết nối OpenAI API
├── system_prompt.txt     # System prompt cho agent
├── .env.example          # Mẫu biến môi trường
└── README.md
```

## Cài đặt

```bash
python -m venv venv
source venv/bin/activate
pip install langgraph langchain-openai gradio python-dotenv
```

Tạo file `.env` từ mẫu:

```bash
cp .env.example .env
```

Điền API key vào `.env`:

```
OPENAI_API_KEY=sk-proj-...
LLM_MODEL=gpt-4o-mini
LLM_TEMPERATURE=0.3
```

## Chạy ứng dụng

**Giao diện web (Gradio):**
```bash
python app.py
```
Mở trình duyệt tại http://127.0.0.1:7860

**Chat CLI:**
```bash
python -m src.agent
```

**Chạy test cases:**
```bash
python run_tests.py
```
Kết quả ghi vào `test_results.md`.

## Nguyên lý hoạt động

Agent chạy theo vòng lặp **ReAct** do LangGraph điều phối:

```
User → [agent node] → có tool call? → [tools node] → [agent node] → ... → trả lời
```

1. `agent_node` nhận toàn bộ lịch sử hội thoại, gọi LLM để quyết định trả lời trực tiếp hay gọi tool
2. Nếu LLM ra lệnh gọi tool, `ToolNode` thực thi và đưa kết quả trở lại vào state
3. Vòng lặp tiếp tục cho đến khi LLM không còn tool call nào → trả về câu trả lời cuối

**Memory:** `MemorySaver` giữ lịch sử hội thoại theo `thread_id`, mỗi session web có thread riêng.

## Các tool

| Tool | Mô tả |
|------|-------|
| `search_flights` | Tìm chuyến bay giữa 2 thành phố, trả về hãng, giờ bay, giá vé |
| `search_hotels` | Tìm khách sạn theo thành phố, lọc theo giá tối đa/đêm |
| `calculate_budget` | Tính tổng chi phí và ngân sách còn lại |

## Điểm đến hỗ trợ

- Chuyến bay: Hà Nội ↔ Đà Nẵng, Phú Quốc, Hồ Chí Minh · Hồ Chí Minh ↔ Đà Nẵng, Phú Quốc
- Khách sạn: Đà Nẵng, Phú Quốc, Hồ Chí Minh

> Dữ liệu mock, chỉ dùng cho mục đích demo.

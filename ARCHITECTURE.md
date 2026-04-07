# Mô tả Logic Chương Trình – TravelBuddy Agent

## 1. Tổng quan

TravelBuddy là một **AI Agent** hoạt động theo mô hình **ReAct** (Reasoning + Acting). Thay vì trả lời trực tiếp, agent có khả năng suy luận xem cần làm gì, gọi tool để lấy dữ liệu thực, rồi tổng hợp kết quả thành câu trả lời hoàn chỉnh.

```
Người dùng
    │
    ▼
┌─────────────┐
│  Gradio UI  │  ←── app.py
│  hoặc CLI   │
└──────┬──────┘
       │ message
       ▼
┌─────────────────────────────────────┐
│           LangGraph Graph           │
│                                     │
│  START → [agent] ──tool_calls──► [tools] ─┐
│               ▲                           │
│               └───────────────────────────┘
│               │ no tool_calls
│              END
└─────────────────────────────────────┘
       │ response
       ▼
  Người dùng
```

---

## 2. Các thành phần chính

### 2.1 State (`AgentState`)

```python
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
```

Toàn bộ trạng thái của agent chỉ là một danh sách `messages`. Reducer `add_messages` tự động **append** message mới vào list thay vì ghi đè, đảm bảo lịch sử hội thoại được tích lũy qua từng bước.

---

### 2.2 Agent Node

**File:** `src/agent.py` → hàm `agent_node`

```
Nhận state
    │
    ├─ Prepend SystemMessage nếu chưa có
    │
    ├─ Gọi LLM (GPT-4o-mini) với toàn bộ messages
    │
    └─ Trả về response (có thể chứa tool_calls hoặc không)
```

- LLM nhận toàn bộ lịch sử hội thoại + system prompt mỗi lần gọi
- Nếu LLM quyết định cần dữ liệu → trả về `AIMessage` có `tool_calls`
- Nếu đủ thông tin để trả lời → trả về `AIMessage` có `content`, không có `tool_calls`
- Có error handling: nếu API lỗi, trả về message thân thiện thay vì crash

---

### 2.3 Tools Node

**File:** `src/tools.py`

`ToolNode` của LangGraph tự động:
1. Đọc `tool_calls` từ `AIMessage` cuối cùng
2. Tìm đúng hàm tool tương ứng theo tên
3. Truyền arguments vào hàm
4. Wrap kết quả thành `ToolMessage` và append vào state

Ba tool hiện có:

| Tool | Input | Output |
|------|-------|--------|
| `search_flights` | `origin`, `destination` | Danh sách chuyến bay (hãng, giờ, giá, hạng) |
| `search_hotels` | `city`, `max_price_per_night` | Danh sách khách sạn (tên, sao, giá, khu vực, rating) |
| `calculate_budget` | `total_budget`, `expenses` | Bảng chi phí và số tiền còn lại |

---

### 2.4 Conditional Edge (`tools_condition`)

Sau mỗi lần `agent_node` chạy, LangGraph kiểm tra:

```
response có tool_calls?
    ├─ Có  → đi sang "tools" node
    └─ Không → đi ra END
```

Đây là cơ chế tạo ra vòng lặp ReAct: agent có thể gọi nhiều tool liên tiếp trước khi trả lời cuối cùng.

---

### 2.5 Memory (`MemorySaver`)

```python
graph = builder.compile(checkpointer=MemorySaver())
```

- Mỗi lần `graph.invoke()` hoặc `graph.stream()` được gọi với cùng `thread_id`, LangGraph tự động load lại toàn bộ lịch sử từ checkpoint
- Mỗi browser session trong Gradio có `thread_id` riêng (sinh bằng `uuid4`) → các user không bị lẫn context
- `MemorySaver` lưu in-memory, reset khi restart server

---

## 3. Luồng xử lý chi tiết

### Ví dụ: "Tôi ở Hà Nội, muốn đi Phú Quốc 2 đêm, budget 5 triệu"

```
Bước 1 — agent_node
  Input:  [HumanMessage("Tôi ở Hà Nội...")]
  LLM suy luận: cần tìm vé máy bay trước
  Output: AIMessage(tool_calls=[search_flights(origin="Hà Nội", destination="Phú Quốc")])

Bước 2 — tools_node
  Thực thi search_flights → trả về danh sách 3 chuyến bay
  Output: ToolMessage(content="Chuyến bay từ Hà Nội → Phú Quốc...")

Bước 3 — agent_node
  Input:  [..., AIMessage(tool_calls), ToolMessage(flights)]
  LLM suy luận: cần tìm khách sạn tiếp
  Output: AIMessage(tool_calls=[search_hotels(city="Phú Quốc", max_price_per_night=2500000)])

Bước 4 — tools_node
  Thực thi search_hotels → trả về danh sách khách sạn lọc theo giá
  Output: ToolMessage(content="Khách sạn tại Phú Quốc...")

Bước 5 — agent_node
  Input:  [..., ToolMessage(flights), AIMessage(tool_calls), ToolMessage(hotels)]
  LLM suy luận: đã có đủ dữ liệu, tổng hợp và trả lời
  Output: AIMessage(content="✈️ Chuyến bay: VietJet Air 16:00...")
          → không có tool_calls → tools_condition → END
```

---

## 4. Luồng dữ liệu qua các file

```
app.py / src/agent.py (__main__)
    │
    │  gọi graph.stream() với thread_id
    ▼
src/agent.py (build_graph)
    │
    ├── agent_node → gọi ChatOpenAI với messages
    │
    └── ToolNode → dispatch đến src/tools.py
                        │
                        └── đọc dữ liệu từ src/data.py
```

---

## 5. System Prompt

**File:** `system_prompt.txt`

Định nghĩa 4 phần:
- `<persona>` — tính cách agent: thân thiện, am hiểu du lịch VN
- `<rules>` — luật xử lý: hỏi thêm nếu thiếu thông tin, không bịa giá
- `<tools_instruction>` — hướng dẫn gọi tool theo thứ tự: flights → hotels → budget
- `<response_format>` — format output chuẩn với emoji ✈️ 🏨 💰
- `<constraints>` — từ chối yêu cầu ngoài phạm vi du lịch nội địa

---

## 6. Xử lý lỗi

| Tình huống | Xử lý |
|-----------|-------|
| API key sai / rate limit | `try/except` trong `agent_node`, trả về message lỗi thân thiện |
| Không tìm thấy chuyến bay | Tool trả về string thông báo, LLM tự giải thích cho user |
| Ngân sách không đủ | `calculate_budget` phát hiện và cảnh báo `⚠️` |
| Input sai format trong `calculate_budget` | Validate từng phần, trả về thông báo lỗi cụ thể |
| `messages` rỗng trong `agent_node` | Guard `not messages` trước khi check `messages[0]` |

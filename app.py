"""Giao diện Gradio cho TravelBuddy agent."""
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent / ".env")

import gradio as gr
from src.agent import graph

# Mỗi browser session có thread_id riêng, lưu trong gr.State
def new_thread_id() -> str:
    return str(uuid.uuid4())

from langchain_core.messages import AIMessage

def chat(message: str, history: list, thread_id: str):
    """Stream response từ agent về ChatInterface."""
    config = {"configurable": {"thread_id": thread_id}}
    partial = ""

    for chunk in graph.stream(
        {"messages": [("human", message)]},
        config=config,
        stream_mode="values",
    ):
        last = chunk["messages"][-1]
        # Chỉ yield AIMessage không có tool_calls (bỏ qua HumanMessage và tool intermediates)
        if (
            isinstance(last, AIMessage)
            and last.content
            and not last.tool_calls
            and last.content != partial
        ):
            partial = last.content
            yield partial

# Khi có additional_inputs, examples phải là list of lists: [message, thread_id]
# thread_id để None — gr.State sẽ tự sinh khi load
EXAMPLES = [
    ["Xin chào! Tôi muốn đi du lịch nhưng chưa biết đi đâu.", None],
    ["Tìm chuyến bay từ Hà Nội đi Đà Nẵng", None],
    ["Tôi ở Hà Nội, muốn đi Phú Quốc 3 đêm, budget 8 triệu. Tư vấn giúp!", None],
    ["Khách sạn ở Hồ Chí Minh giá dưới 500k/đêm có gì?", None],
    ["Tôi có 5 triệu, muốn đi Đà Nẵng 2 ngày từ Hà Nội", None],
]

demo = gr.ChatInterface(
    fn=chat,
    title="✈️ TravelBuddy",
    description="Trợ lý du lịch nội địa Việt Nam · Powered by LangGraph + GPT-4o-mini",
    examples=EXAMPLES,
    cache_examples=False,
    additional_inputs=[gr.State(new_thread_id)],
)

if __name__ == "__main__":
    demo.launch(server_port=7860, share=False)

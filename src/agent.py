import os
import uuid
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from langchain_core.messages import SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from typing_extensions import TypedDict

from src.tools import calculate_budget, search_flights, search_hotels, search_hotels_by_area

load_dotenv()

# ── Paths ────────────────────────────────────────────────────
_ROOT = Path(__file__).parent.parent
SYSTEM_PROMPT = (_ROOT / "system_prompt.txt").read_text(encoding="utf-8")

# ── State ────────────────────────────────────────────────────
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]

# ── LLM & Tools ──────────────────────────────────────────────
_tools = [search_flights, search_hotels, search_hotels_by_area, calculate_budget]
_llm = ChatOpenAI(
    model=os.getenv("LLM_MODEL", "gpt-4o-mini"),
    temperature=float(os.getenv("LLM_TEMPERATURE", "0.3")),
    streaming=True,
)
_llm_with_tools = _llm.bind_tools(_tools)

# ── Nodes ────────────────────────────────────────────────────
def agent_node(state: AgentState) -> dict:
    messages = state["messages"]
    if not messages or not isinstance(messages[0], SystemMessage):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(messages)

    try:
        response = _llm_with_tools.invoke(messages)
    except Exception as e:
        print(f"  [Error] LLM call failed: {e}")
        from langchain_core.messages import AIMessage
        return {"messages": [AIMessage(content="Xin lỗi, tôi gặp sự cố kết nối. Vui lòng thử lại.")]}

    if response.tool_calls:
        for tc in response.tool_calls:
            print(f"  [Tool] {tc['name']}({tc['args']})")
    else:
        print("  [Agent] Trả lời trực tiếp")

    return {"messages": [response]}

# ── Graph ────────────────────────────────────────────────────
def build_graph():
    builder = StateGraph(AgentState)
    builder.add_node("agent", agent_node)
    builder.add_node("tools", ToolNode(_tools))
    builder.add_edge(START, "agent")
    builder.add_conditional_edges("agent", tools_condition)
    builder.add_edge("tools", "agent")
    return builder.compile(checkpointer=MemorySaver())

graph = build_graph()

# ── Chat loop ────────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 60)
    print("TravelBuddy – Trợ lý Du lịch Thông minh")
    print("Gõ 'quit' để thoát")
    print("=" * 60)

    # Mỗi session có thread_id riêng để giữ memory
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}

    while True:
        user_input = input("\nBạn: ").strip()
        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit", "q"):
            print("Tạm biệt! Chúc bạn có chuyến đi vui vẻ 🌏")
            break

        print("\nTravelBuddy: ", end="", flush=True)

        # Streaming: chỉ in AIMessage cuối (bỏ qua tool call intermediates)
        final_content = ""
        for chunk in graph.stream(
            {"messages": [("human", user_input)]},
            config=config,
            stream_mode="values",
        ):
            last = chunk["messages"][-1]
            if (
                hasattr(last, "content")
                and last.content
                and not getattr(last, "tool_calls", None)
                and last.content != final_content
            ):
                print(last.content[len(final_content):], end="", flush=True)
                final_content = last.content

        print()  # newline sau khi stream xong

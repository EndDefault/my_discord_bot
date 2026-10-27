from ai_agent.timer import time_checker
from langchain_core.tools import tool


@tool
@time_checker
def add(a : int, b : int) -> int:
    """두 정수를 더한다."""
    return a + b

@tool
@time_checker
def multiply(a: int, b: int) -> int:
    """두 정수를 곱하다."""
    return a * b


tools = [add, multiply]
# tools_by_name = {item.name: item for item in tools}


# def tool_log(call):
#     """사용된 툴의 이름, 인자, 결과를 출력"""
#     selected_tool = tools_by_name[call["name"]]
#     tool_message = selected_tool.invoke(call)
#     print(f"실행 툴 : {call["name"]}, 인자 : {call["args"]}, 결과 : {tool_message.content}")

# def tool_log(call):
#     """사용된 툴의 이름, 인자, 결과를 출력"""
#     selected_tool = tools_by_name[call["name"]]
#     tool_message = selected_tool.invoke(call)

#     print(
#         f"실행 툴 : {call['name']}, "
#         f"인자 : {call['args']}, "
#         f"결과 : {tool_message.content}"
#     )

#     return tool_message

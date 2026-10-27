
# from langgraph.checkpoint.memory import InMemorySaver
from pathlib import Path
from langgraph.checkpoint.sqlite import SqliteSaver
from ai_agent.build_ai import build_graph

# import lmstudio as lms

# 서버를 킬 필요 없이 실행 가능
# with lms.Client() as client:
#     model = client.llm.model("qwen/qwen3.5-9b")
#     result = model.respond("Who are you, and what can you do?")
#     print(result)
    

# 호출 방식	    |   ‘Start Server’ 필요 여부
# lms.Client() — SDK 1.5.0 이상	    |   별도로 켤 필요 없음

   


def print_stream(graph, question, config):
    print("AI : ", end="")
    
    for part in graph.stream(
        {"messages": [{"role": "user", "content": question}]},
        config=config,
        stream_mode="messages",
        version="v2",
    ):
        
        chunk, metadata = part["data"]
        if metadata.get("langgraph_node") == "model":
            if chunk.text:
                print(chunk.text, end="", flush=True)
    print() 

# def print

# tool사용 로그
def tool_log(messages):
    
    messages2 = []
    for message in reversed(messages):
        # message.pretty_print()
        if message.type == "human":
            break

        messages2.insert(0, message)

    for message in messages2:
        message.pretty_print()

    # print("=================================")
    # print("AI:", messages[-1].content)


# --------------------------------------------------------
    
def ask_agent(question, db_path, thread_id):

    if not thread_id:
            thread_id = "chat-1"
    
    config = {
        "configurable": {
            "thread_id": thread_id,
        },
        "recursion_limit": 20,
    }
        
        
    with SqliteSaver.from_conn_string(str(db_path)) as checkpointer:
        graph = build_graph(checkpointer)
        result = graph.invoke(
            {"messages": [{"role": "user", "content": question}]},
            config=config,
        )
        tool_log(result["messages"])

        # return result["messages"]
        return f"{result["messages"][-1].content}"


def main():

    db_path = Path(__file__).resolve().parent / "chat_history.db"

    thread_id = input("대화 ID를 입력하세요 [chat-1]: ").strip()

    if not thread_id:
        thread_id = "chat-1"

    config = {
        "configurable": {
            "thread_id": thread_id,
        },
        "recursion_limit": 20,
    }

    print(f"현재 대화: {thread_id}")





    with SqliteSaver.from_conn_string(str(db_path)) as checkpointer:
        graph = build_graph(checkpointer)

        while True:
            question = input("사용자: ").strip()

            if question in ("exit", "종료"):
                break

            if not question:
                continue


            if question == "/history":
                snapshot = graph.get_state(config)
                history = snapshot.values.get("messages", [])
                # 이 줄은 상태에서 메시지 목록을 꺼냅니다. 아직 기록이 없으면 빈 목록 []을 사용합니다.

                if not history:
                    print("저장된 대화가 없습니다.")
                else:
                    for message in history:
                        message.pretty_print()

                continue

            if question == "/reset":
                answer = input(
                    f"{thread_id}의 기록을 모두 삭제할까요? [Y/N]: "
                ).strip().lower()

                if answer == "y":
                    checkpointer.delete_thread(thread_id)
                    # 이 줄은 선택한 대화 ID의 모든 체크포인트와 관련 기록을 삭제합니다.
                    print("대화 기록을 삭제했습니다.")

                continue

            # 사용자 질문 + 모델 응답 + 도구 결과를 모두 보관
            messages = ask_agent(question = question, thread_id = thread_id, db_path = db_path)

            # messages2 = []
            # for message in reversed(messages):
            #     # message.pretty_print()
            #     if message.type == "human":
            #         break
            #     messages2.insert(0, message)

            # for message in messages2:
            #     message.pretty_print()

            print("================================== 최종 출력 ==================================")
            print("AI:", messages)

            
            # print_stream() 

if __name__ == "__main__":
    main()

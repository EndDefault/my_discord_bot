from langchain_openai import ChatOpenAI
from ai_agent.ai_tool import tools
from langchain.agents import create_agent
# from langchain_ollama import ChatOllama

# ollama
# model = ChatOllama(
#     model = "qwen3:14b",
#     temperature=0,
#     reasoning=False,
# )

model = ChatOpenAI(
    model="qwen/qwen3.5-9b",
    base_url="http://localhost:1234/v1",
    api_key="lm-studio",
    temperature=0.2,
    timeout=120,
)

SYSTEM_PROMPT = (
    "당신은 계산을 돕는 AI입니다. "
    "사용자에게 하는 설명과 최종 답변은 반드시 한국어로 작성하세요. "
    "중국어나 한자를 사용하지 마세요. "
    "계산이 필요하면 제공된 도구를 사용하세요."
)

def build_graph(checkpoint):
     return create_agent(
        model=model,
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
        checkpointer=checkpoint,
    )
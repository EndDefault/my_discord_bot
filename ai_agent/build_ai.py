from langchain_openai import ChatOpenAI
from ai_agent.ai_tool import tools
from langchain.agents import create_agent
from langchain_ollama import ChatOllama
import os
from pathlib import Path
from dotenv import load_dotenv

# 실행 위치와 관계없이 프로젝트 최상위의 .env를 읽습니다.
BASE_DIR = Path(__file__).resolve().parent.parent

ENV_PATH = BASE_DIR / ".env"
load_dotenv(ENV_PATH)

ai_model = os.getenv("AI_MODEL")
ai_provider = os.getenv("AI_PROVIDER").strip().lower()

if ai_provider == "ollama":
    ai_model = (ai_model).strip()
    model = ChatOllama(
        model=ai_model,
        temperature=0,
        reasoning=False,
    )
elif ai_provider == "lm_studio":
    ai_model = (ai_model or "qwen/qwen3.5-9b").strip()
    model = ChatOpenAI(
        model=ai_model,
        base_url="http://localhost:1234/v1",
        api_key="lm-studio",
        temperature=0.2,
        timeout=120,
    )
else:
    raise ValueError("AI_PROVIDER는 ollama 또는 lm_studio로 설정하세요.")

SYSTEM_PROMPT = (
    "당신은 계산을 돕는 AI입니다. "
    "사용자에게 하는 설명과 최종 답변은 반드시 한국어로 작성하세요. "
    "중국어나 한자를 사용하지 마세요. "
    "계산이 필요하면 제공된 도구를 사용하세요."
    "</think> 이전 부분은 AI의 생각을 나타내며, 최종 답변에 포함되지 않습니다. "
)

def build_graph(checkpoint):
     return create_agent(
        model=model,
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
        checkpointer=checkpoint,
    )

def main():
    print(ai_model, ai_provider)
    print(model)

if __name__ == "__main__":
    main()

"""도구 사용 측: MCP 도구를 가져와 LangChain 에이전트에 연결합니다."""

import argparse
import asyncio
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from langchain.agents import create_agent
from langchain.mcp import MCPAdapter


@asynccontextmanager
async def connect_tools(server_url: str | None = None):
    """URL이 없으면 옆의 계산 서버를 실행하고, 있으면 해당 서버에 연결합니다."""
    if server_url is None:
        target = {
            "mcpServers": {
                "calculator": {
                    "command": sys.executable,
                    "args": [str(Path(__file__).with_name("calculator_server.py").resolve())],
                    "transport": "stdio",
                }
            }
        }
    else:
        target = server_url

    async with MCPAdapter(target) as adapter:
        # 서버가 공개한 도구를 LangChain에서 사용할 수 있는 도구로 가져옵니다.
        tools = await adapter.list_tools()
        yield tools


async def ask_with_mcp(model, question: str, server_url: str | None = None):
    """이미 생성한 채팅 모델에 MCP 도구를 연결해 질문합니다."""
    async with connect_tools(server_url) as tools:
        agent = create_agent(model=model, tools=tools)
        return await agent.ainvoke({
            "messages": [{"role": "user", "content": question}]
        })


async def show_tools(server_url: str | None = None):
    """AI 모델 없이 서버 연결과 도구 목록 조회만 확인합니다."""
    async with connect_tools(server_url) as tools:
        for tool in tools:
            print(f"{tool.name}: {tool.description}")


def main():
    parser = argparse.ArgumentParser(description="MCP 서버의 도구 목록을 확인합니다.")
    parser.add_argument("--url", help="연결할 MCP 서버의 HTTP(S) 주소")
    args = parser.parse_args()
    asyncio.run(show_tools(args.url))


if __name__ == "__main__":
    main()

# MCP 서버와 클라이언트

이 폴더에는 도구를 제공하는 예제와 도구를 가져오는 예제가 있습니다.

| 파일 | 역할 |
| --- | --- |
| `calculator_server.py` | `add`, `multiply` 함수를 MCP 도구로 공개하는 서버 |
| `tool_client.py` | `MCPAdapter`로 서버의 도구를 가져오는 클라이언트 |

기존 MCP 서버의 도구를 사용하려면 클라이언트에서 연결하면 됩니다. 계산 서버는 직접 서버를 만드는 방법을 보여 주고, 로컬 연결을 확인하기 위한 예제입니다.

## 설치와 연결 확인

프로젝트 최상위 폴더에서 실행합니다. Python SDK v2와 LangChain 1.4 이상의 MCP 기능을 사용합니다.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m mcp_server.tool_client
```

클라이언트가 현재 Python 실행 파일로 계산 서버를 자동 실행하고 도구 목록을 출력합니다. 계산 서버를 별도 터미널에서 먼저 실행할 필요는 없습니다. 이 확인에는 AI 모델이나 Discord 접속이 필요하지 않습니다.

기존 HTTP MCP 서버에 연결하려면 실제 주소를 지정합니다. 다음 주소는 예시이므로 사용 중인 서버 주소로 바꿔야 합니다.

```powershell
.\.venv\Scripts\python.exe -m mcp_server.tool_client --url "http://localhost:8000/mcp"
```

이 예제의 URL 연결은 별도 인증이 필요 없는 서버를 기준으로 합니다. 인증이 필요한 서비스는 해당 서비스의 인증 설정을 추가해야 합니다.

## 에이전트에서 사용하기

`tool_client.py`의 `ask_with_mcp()`는 전달받은 모델로 에이전트를 생성하고 MCP 도구를 연결합니다. 이미 비동기 함수 안에 있다면 아래처럼 호출할 수 있습니다.

```python
from mcp_server.tool_client import ask_with_mcp

# model은 이미 생성한 ChatOllama 또는 ChatOpenAI 객체입니다.
# server_url을 생략하면 로컬 계산 서버를 사용합니다.
result = await ask_with_mcp(model, "2와 3을 더해줘")
print(result["messages"][-1].content)
```

외부 MCP 서버를 사용하려면 `server_url` 인자를 추가합니다. 서버의 도구가 현재 모델의 도구 호출 기능과 호환되어야 합니다.

직접 도구를 호출하려면 연결 범위 안에서 `await tool.ainvoke({...})`를 사용합니다. 여러 서버를 묶는 설정에서는 도구 이름에 서버 이름이 붙을 수 있으므로 `show_tools()`로 실제 이름을 확인하세요.

현재 Discord 봇의 `build_graph()`에는 이 클라이언트를 아직 연결하지 않았습니다. 봇은 기존 `ai_agent/ai_tool.py`의 도구를 계속 사용합니다. 이 예제는 질문마다 새 에이전트를 만들며 대화 기록 저장은 포함하지 않습니다.

## 서버 작성 시 주의할 점

`calculator_server.py`는 `stdio`로 통신합니다. 서버에서 일반 `print()`로 로그를 출력하면 MCP 통신에 섞이므로 `logging`을 사용합니다. 클라이언트의 화면 출력에는 `print()`를 사용할 수 있습니다.

LangChain의 `langchain.mcp` 기능은 현재 베타입니다.

- [LangChain MCP 도구 연결](https://docs.langchain.com/oss/python/langchain/mcp/tools)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)

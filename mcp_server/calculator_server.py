"""도구 제공 측: add와 multiply를 MCP 도구로 공개하는 예제 서버."""

from mcp.server import MCPServer

# MCP 서버 객체 생성
mcp = MCPServer("calculator")


@mcp.tool()
def add(a: int, b: int) -> int:
    """두 정수를 더합니다."""
    return a + b


@mcp.tool()
def multiply(a: int, b: int) -> int:
    """두 정수를 곱합니다."""
    return a * b


if __name__ == "__main__":
    # 클라이언트가 이 파일을 실행하고 표준 입력/출력으로 요청을 주고받습니다.
    # 일반 print()는 통신을 방해하므로 서버 로그는 logging을 사용하세요.
    mcp.run(transport="stdio")

import asyncio
import io
import os
import sys
from pathlib import Path

import discord
from discord import app_commands
from dotenv import load_dotenv
from langgraph.checkpoint.memory import InMemorySaver

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from ai_agent.agent_core import build_agent, ask_agent
from ai_agent.discord_bot.voice_commands import register_voice_commands, speak_text


class AgentBot(discord.Client):
    def __init__(self):
        # 슬래시 명령만 사용하므로 일반 메시지 내용을 읽는 권한은 필요 없습니다.

        # Discord에서 어떤 종류의 이벤트를 받을지 정하는 기본 설정을 만들어. 예를 들어 접속이나 음성 상태 같은 이벤트가 있어.
        # 일반 메시지 본문을 읽는 message_content 설정은 기본으로 켜지지 않아. 지금은 /ask 같은 슬래시 명령을 받으므로 필요하지 않아.
        super().__init__(intents=discord.Intents.default())
        # CommandTree는 /ping, /ask, /join 같은 슬래시 명령어를 등록하고 관리하는 객체야.
        self.tree = app_commands.CommandTree(self)
        self.agent = None
        self.owner_id = None
        # Lock은 한 번에 하나의 작업만 특정 구간에 들어가도록 하는 장치야.
        # ask_lock	AI 질문 처리의 중복 실행 제어
        # voice_lock	음성 생성·재생·이동 작업이 겹치지 않도록 제어
        self.ask_lock = asyncio.Lock()
        self.voice_lock = asyncio.Lock()

    # async def는 비동기 함수라는 뜻이야. 이 안에서는 await를 사용해서 네트워크 응답 등을 기다릴 수 있어.
    async def setup_hook(self):
        # Discord에 이 봇 애플리케이션의 정보를 요청하고, 응답을 받으면 app에 저장해.
        # await : “결과가 올 때까지 이 함수의 다음 줄은 기다려. 그동안 다른 비동기 작업은 실행해도 돼.”
        app = await self.application_info()
        self.owner_id = app.team.owner_id if app.team else app.owner.id
        self.agent = build_agent(InMemorySaver(), enable_tools=False)
        # 로컬에 정의한 슬래시 명령을 Discord에 등록합니다.
        # 앞에서 CommandTree에 등록해 둔 명령어 정보를 Discord 서버 쪽에 반영하는 작업이야. 그래야 Discord에서 /ask 같은 명령을 선택할 수 있어.
        commands = await self.tree.sync()
        print(f"[명령 등록] {len(commands)}개", flush=True)

    async def on_ready(self):
        print(f"[연결 완료] {self.user}", flush=True)


bot = AgentBot()

@bot.tree.command(name="ask", description="AI에게 질문합니다. 음성 채널 연결 시 음성으로 답합니다. 소유자 전용.")
# 건 명령어의 입력 항목 설명이야.
# 아래 함수에 있는 question 매개변수를 가리켜.
@app_commands.describe(question="AI에게 전달할 질문")
async def ask(interaction: discord.Interaction, question: str):
    print("[/ask 접수] 명령 도착", flush=True)
    if interaction.user.id != bot.owner_id:
        await interaction.response.send_message("현재는 봇 애플리케이션 소유자만 사용할 수 있습니다.", ephemeral=True)
        return
    question = question.strip()
    if not question or len(question) > 4000:
        await interaction.response.send_message("질문은 1~4,000자로 입력해주세요.", ephemeral=True)
        return
    if bot.ask_lock.locked():
        await interaction.response.send_message("이전 질문을 처리 중입니다. 답변 후 다시 요청해주세요.", ephemeral=True)
        return
    async with bot.ask_lock:
        # 먼저 접수 응답을 보내고, 모델은 별도 스레드에서 실행합니다.
        # 답변을 채널 기록에 남깁니다. 채널을 볼 수 있는 사람에게 공개됩니다.
        await interaction.response.defer(thinking=True, ephemeral=False)
        thread_id = f"discord:{interaction.guild_id or 'dm'}:{interaction.channel_id}:{interaction.user.id}"
        try:
            print("[/ask 처리] AI 답변 생성 시작", flush=True)
            answer = await asyncio.to_thread(ask_agent, bot.agent, question, thread_id)
            print("[/ask 처리] AI 답변 생성 완료", flush=True)
            if not isinstance(answer, str) or not answer.strip():
                await interaction.edit_original_response(content="모델이 텍스트 답변을 반환하지 않았습니다. 다시 질문해주세요.")
            else:
                await deliver_answer(interaction, answer)
        except Exception as error:
            print(f"[/ask 오류] {type(error).__name__}: {error}", flush=True)
            await interaction.edit_original_response(content="답변 처리에 실패했습니다. Ollama 실행 상태와 qwen3:14b 모델을 확인해주세요.")

def main():
    # CMD의 현재 위치와 관계없이 bot.py 옆의 .env를 읽습니다.
    load_dotenv(Path(__file__).with_name(".env"))
    token = os.getenv("DISCORD_BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit("bot.py 옆 .env에 DISCORD_BOT_TOKEN을 설정해주세요.")
    try:
        # 실행
        bot.run(token)
    except discord.LoginFailure:
        raise SystemExit("봇 로그인 실패: .env의 토큰이 유효한지 확인해주세요.") from None


if __name__ == "__main__":
    main()

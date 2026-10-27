import discord
from discord import app_commands
import logging
import asyncio

def register_chat_commands(tree):
    @tree.command(name="ping", description="봇의 응답을 확인합니다.")
    async def ping(interaction: discord.Interaction):
        await interaction.response.send_message("응답 확인 완료")


def ask_question(tree, ask_lock, get_user_response, speech_text):
    @tree.command(name="ask", description="AI에게 질문합니다.")
    @app_commands.describe(question="AI에게 전달할 질문")
    async def ask(interaction: discord.Interaction, question: str):

        voice_client = (
            interaction.guild.voice_client
            if interaction.guild is not None
            else None
        )

        # 1. 먼저 접수하고 처리 중 표시/ thinking=True: Discord에 봇이 응답을 준비 중이라는 표시를 띄웁니다.
        await interaction.response.defer(thinking=True)

        try:
            # 2. Discord 이벤트 처리를 막지 않도록 별도 스레드에서 AI 실행
            # async with ask_lock: 안에는 한 번에 하나의 요청만 들어갑니다.
            async with ask_lock:
                # asyncio.to_thread(...): get_user_response(interaction, question)을 별도 스레드에서 실행합니다.
                user_response = await asyncio.to_thread(
                    get_user_response,
                    interaction,
                    question,
                )

            if voice_client is not None and voice_client.is_connected():
                success = await speech_text(
                    interaction=interaction,
                    voice_client=voice_client,
                    text=user_response,
                )

                if success:
                    return
                
            # 3. 완성된 답변 전송
            for start in range(0, len(user_response), 2000):
                part = user_response[start:start + 2000]
                await interaction.followup.send(part)

        except Exception:
            # 오류가 발생한 위치와 원인까지 함께 출력한다
            logging.exception("AI 답변 처리 실패")

            await interaction.followup.send(
                "답변 처리 중 오류가 발생했습니다. 잠시 후 다시 시도해주세요."
            )
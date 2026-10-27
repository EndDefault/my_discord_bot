import os
from pathlib import Path
from discord import app_commands

import discord
from dotenv import load_dotenv
import logging

import asyncio
from ai_agent.main import ask_agent
from tts.speech import text_to_speech

from commands.chat import register_chat_commands, ask_question
from commands.voice import (
    bot_join_channel,
    bot_leave_channel,
    bot_voice_test,
)
from commands.files import register_file_commands

intents = discord.Intents.default()
# 봇이 Discord에서 어떤 종류의 이벤트를 받을지 기본 설정을 만듭니다. 
# 예를 들어 메시지 도착이나 서버 관련 이벤트가 있어요. 
# 서버에서의 관리자 권한과는 다른 개념입니다.
client = discord.Client(intents=intents)
# 그 설정을 사용해 Discord 연결과 이벤트 처리를 담당할 객체를 만듭니다. 
# 앞으로 이 client에 “접속하면 무엇을 할지”, “질문을 받으면 무엇을 할지”를 등록하게 됩니다
tree = app_commands.CommandTree(client)

ask_lock = asyncio.Lock()




def get_user_response(interaction, user_question):
    thread_id = (
        f"discord:{interaction.guild_id or 'dm'}:"
        f"{interaction.channel_id}:"
        f"{interaction.user.id}"
    )
    # interaction.user.id       # 누가 실행했는지
    # interaction.channel_id    # 어느 채널인지
    # interaction.guild_id      # 어느 서버인지

    db_path = Path(__file__).resolve().parent / "agent_db" /"chat_history.db"
    response = ask_agent(question=user_question, thread_id=thread_id, db_path=db_path)

    return response





async def speech_text(interaction, voice_client, text):
    # 중간에 실패해도 finally에서 안전하게 정리하기 위한 초기값
    source = None
    audio_path = None
    playback_started = False
    finished = asyncio.Event()
    loop = asyncio.get_running_loop()
    playback_errors = []

    try:
        # 1. 문장을 MP3로 변환
        audio_path = await text_to_speech(text)

        # 2. 이미 말하고 있다면 이번 재생은 하지 않음
        if voice_client.is_playing() or voice_client.is_paused():
            await interaction.followup.send(
                "현재 다른 음성을 재생 중입니다."
            )
            return False
        
        # 3. MP3를 Discord에서 재생할 오디오로 준비
        source = discord.FFmpegOpusAudio(str(audio_path))

        # source를 만든 뒤 정의해야 실제 오디오 객체가 보관됩니다.
        def after_play(error, audio_source=source):
            try:
                if error is not None:
                    playback_errors.append(error)

                # Windows에서 MP3를 지울 수 있도록 FFmpeg부터 종료
                audio_source.cleanup()
            except Exception as cleanup_error:
                playback_errors.append(cleanup_error)
            finally:
                # 별도 재생 스레드에서 완료 신호 전달
                loop.call_soon_threadsafe(finished.set)

        # 처리 중 표시를 지운 다음 재생 시작
        await interaction.delete_original_response()
        voice_client.play(source, after=after_play)
        playback_started = True

        # 다른 명령은 처리하면서, 이번 재생이 끝날 때까지 대기
        await finished.wait()

        if playback_errors:
            raise RuntimeError("음성 재생 또는 정리에 실패했습니다.") from playback_errors[0]

        # 오류 없이 재생까지 마쳤으므로 음성 전달 성공
        return True

    except Exception:
        logging.exception("음성 생성 또는 재생 실패")
        await interaction.followup.send("음성 처리에 실패했습니다.", ephemeral=True)
        return False

    finally:
        # 명령 작업이 취소된 경우에도 재생 종료를 확인한 후 파일 삭제
        if playback_started and not finished.is_set():
            if voice_client.source is source:
                voice_client.stop()
            await finished.wait()

        try:
            # 재생 시작 전 실패한 오디오만 여기서 직접 정리
            if source is not None and not playback_started:
                source.cleanup()
        finally:
            if audio_path is not None:
                try:
                    audio_path.unlink(missing_ok=True)
                except OSError:
                    logging.exception("음성 파일 삭제 실패: %s", audio_path)

                    




@client.event
async def on_ready():
    await tree.sync()
    print(f"접속 완료: {client.user}")


def main():

    load_dotenv(Path(__file__).with_name(".env"))

    token = os.getenv("DISCORD_BOT_TOKEN")
    if not token:
        raise RuntimeError(".env에 DISCORD_BOT_TOKEN이 없습니다.")

    
    register_chat_commands(tree)

    ask_question(
        tree,
        ask_lock,
        get_user_response,
        speech_text,
    )

    bot_join_channel(tree)
    bot_leave_channel(tree)
    bot_voice_test(tree, speech_text)

    register_file_commands(tree)
    
    client.run(token)


if __name__ == "__main__":
    main()

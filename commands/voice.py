import discord
from discord import app_commands
import logging

def bot_join_channel(tree):
    @tree.command(name="join", description="내가 있는 음성 채널에 접속합니다.")
    @app_commands.guild_only()
    async def join(interaction: discord.Interaction):
        # 명령을 실행한 사용자의 음성 상태 객체	내가 어느 채널에 있는지, 마이크가 음소거인지 등
        user_voice = interaction.user.voice

        # await: 메시지 전송이 끝날 때까지 기다림
        # ephemeral=True: 명령을 실행한 사람에게만 보이도록 전송
        if user_voice is None or user_voice.channel is None:
            await interaction.response.send_message(
                "먼저 음성 채널에 들어가 주세요.",
                ephemeral=True,
            )
            return

        await interaction.response.defer(thinking=True)

        
        try:
            # 사용자가 접속한 음성 채널 객체	게임방 채널
            channel = user_voice.channel
            # 이 서버에서 봇의 음성 연결 객체	봇이 연결된 대기방에서 이동·재생·퇴장할 수 있는 객체
            voice_client = interaction.guild.voice_client

            if voice_client is None:
                await channel.connect()
            elif voice_client.channel != channel:
                await voice_client.move_to(channel)

            await interaction.followup.send(
                f"{channel.name}에 접속했습니다."
            )

        except Exception:
            logging.exception("음성 채널 접속 실패")
            await interaction.followup.send("음성 채널 접속에 실패했습니다.")


def bot_leave_channel(tree):
    @tree.command(name="leave", description="음성 채널에서 나갑니다.")
    @app_commands.guild_only()
    async def leave(interaction: discord.Interaction):
        voice_client = interaction.guild.voice_client

        if voice_client is None:
            await interaction.response.send_message(
                "현재 접속한 음성 채널이 없습니다.",
                ephemeral=True,
            )
            return

        await interaction.response.defer(thinking=True)

        try:
            await voice_client.disconnect()
            await interaction.followup.send("음성 채널에서 나왔습니다.")

        except Exception:
            logging.exception("음성 채널 퇴장 실패")
            await interaction.followup.send("음성 채널 퇴장에 실패했습니다.")

def bot_voice_test(tree, speech_text):
    @tree.command(name="say", description="입력한 문장을 음성으로 읽습니다.")
    @app_commands.guild_only()
    @app_commands.describe(text="읽을 문장")
    async def say(interaction: discord.Interaction, text: str):
        voice_client = interaction.guild.voice_client

        if voice_client is None or not voice_client.is_connected():
            await interaction.response.send_message(
                "먼저 /join으로 봇을 음성 채널에 불러주세요.",
                ephemeral=True,
            )
            return

        await interaction.response.defer(thinking=True, ephemeral=True)

        success = await speech_text(
            interaction=interaction,
            voice_client=voice_client,
            text=text,
        )

        if success:
            return
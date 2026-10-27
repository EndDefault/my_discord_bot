import logging
import os
from pathlib import Path
from uuid import uuid4

import discord
from discord import app_commands


def register_file_commands(tree):
    @tree.command(name="upload", description="파일을 저장합니다.")
    @app_commands.describe(attachment="저장할 파일")
    async def upload(
        interaction: discord.Interaction,
        attachment: discord.Attachment,
    ):
        await interaction.response.defer(
            thinking=True,
            ephemeral=True,
        )

        try:
            # .env에서 저장 폴더 읽기
            upload_dir = Path(os.getenv("UPLOAD_DIR") or "uploads")

            # files.py의 상위 두 번째 폴더가 discord_bot
            if not upload_dir.is_absolute():
                base_dir = Path(__file__).resolve().parents[1]
                upload_dir = base_dir / upload_dir

            upload_dir.mkdir(parents=True, exist_ok=True)

            # 같은 이름의 파일을 덮어쓰지 않도록 고유 이름 추가
            filename = Path(attachment.filename).name
            save_path = upload_dir / f"{uuid4().hex}_{filename}"

            await attachment.save(save_path)

        except Exception:
            logging.exception("파일 저장 실패")
            await interaction.followup.send(
                "파일 저장에 실패했습니다.",
                ephemeral=True,
            )
            return

        await interaction.followup.send(
            f"저장 완료: {filename}",
            ephemeral=True,
            allowed_mentions=discord.AllowedMentions.none(),
        )
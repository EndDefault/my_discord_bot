"""Discord와 독립적으로 사용할 수 있는 TTS 함수."""

from pathlib import Path
from uuid import uuid4

import edge_tts


OUTPUT_DIR = Path(__file__).resolve().parent / "output"
DEFAULT_VOICE = "ko-KR-SunHiNeural"


async def text_to_speech(text: str, voice: str = DEFAULT_VOICE) -> Path:
    """문장을 MP3로 저장하고 완성된 파일의 절대 경로를 반환합니다."""
    text = text.strip()
    if not text:
        raise ValueError("읽을 문장을 입력해 주세요.")

    # 실행한 CMD 위치와 관계없이 tts/output에 저장합니다.
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    # 요청마다 다른 파일명을 사용해 이전 음성을 덮어쓰지 않습니다.
    output_path = OUTPUT_DIR / f"speech_{uuid4().hex}.mp3"

    try:
        # 텍스트를 온라인 음성 서비스에 보내고 저장 완료를 기다립니다.
        speech = edge_tts.Communicate(text=text, voice=voice)
        await speech.save(str(output_path))
    except BaseException:
        # 실패하거나 취소된 요청의 미완성 파일은 남기지 않습니다.
        output_path.unlink(missing_ok=True)
        raise

    return output_path

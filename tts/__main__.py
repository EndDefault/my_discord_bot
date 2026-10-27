"""실행: 프로젝트 루트에서 py -m ai_agent.tts"""

import asyncio
from time import perf_counter

from .speech import text_to_speech


def main():
    text = input("음성으로 만들 문장: ")
    started = perf_counter()
    try:
        output_path = asyncio.run(text_to_speech(text))
    except Exception as error:
        print(f"음성 생성 실패 ({type(error).__name__}): {error}")
        print("입력 문장, 인터넷 연결 및 edge-tts 설치 상태를 확인해 주세요.")
        return

    print(f"[TTS] {perf_counter() - started:.2f}초")
    print(f"저장 완료: {output_path}")
    print("위 MP3 파일을 열어 들어보세요.")


if __name__ == "__main__":
    main()

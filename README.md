# Discord AI Bot

LM Studio의 로컬 모델을 LangChain/LangGraph에 연결한 Discord 봇입니다. AI 대화, 계산 도구 호출, SQLite 대화 기록, 음성 재생과 파일 업로드를 실험합니다.

## 실행 환경

- Python 3.12 이상
- LM Studio의 OpenAI 호환 서버: `http://localhost:1234/v1`
- 서버·모델: 프로젝트 최상위 `.env`의 `AI_PROVIDER`, `AI_MODEL`에서 변경
- Discord 봇 토큰 및 서버 초대
- 음성 기능용 FFmpeg: PATH에 등록
- Edge TTS 이용을 위한 인터넷 연결

## 설치 및 실행

프로젝트 루트에서 실행합니다.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

`.env`의 `DISCORD_BOT_TOKEN`에 본인 봇 토큰을 입력합니다. LM Studio에서 모델과 API 서버를 준비한 뒤 실행합니다.

AI 설정도 같은 `.env`에 작성합니다. `AI_PROVIDER`는 `lm_studio` 또는 `ollama`를 지원하고, `AI_MODEL`에는 해당 서버에 설치한 모델 이름을 입력합니다.

```dotenv
AI_PROVIDER=lm_studio
AI_MODEL=qwen/qwen3.5-9b
```

Ollama를 사용하려면 `AI_PROVIDER=ollama`로 바꾸고 모델 이름을 지정하세요(예: `AI_MODEL=qwen3:14b`). 설정을 바꾼 뒤에는 실행 중인 봇을 재시작합니다. 이미 실행 환경에 지정된 환경변수가 있으면 `.env`보다 우선합니다.

```powershell
.\.venv\Scripts\python.exe main.py
```

Discord에서 봇에 채널 보기·메시지 전송·음성 연결·말하기 권한을 부여합니다.

## 명령어

- `/ping`: 응답 확인
- `/ask`: AI 질문. 봇이 음성 채널에 연결되어 있으면 음성으로 답변
- `/join`: 사용자의 음성 채널에 접속
- `/leave`: 음성 채널에서 퇴장
- `/say`: 입력 문장을 음성으로 재생
- `/upload`: 첨부 파일 저장 (`UPLOAD_DIR`, 기본값 `uploads`)

현재 `/upload`는 파일 저장 기능이며, 저장한 이미지를 AI가 분석하는 기능은 아직 연결하지 않았습니다. Edge TTS를 사용하면 읽을 텍스트가 온라인 음성 서비스로 전달됩니다.

## 터미널 대화

```powershell
.\.venv\Scripts\python.exe -m ai_agent.main
```

대화 ID별 기록을 저장하며 `/history`, `/reset`, `exit`를 사용할 수 있습니다.

## 파일 구성

- `main.py`: Discord 실행 및 AI·음성 기능 연결
- `commands/`: 채팅·음성·파일 명령
- `ai_agent/build_ai.py`: 모델·시스템 프롬프트·에이전트 생성
- `ai_agent/ai_tool.py`: 계산 도구
- `ai_agent/main.py`: SQLite 기록과 질문 처리, 터미널 실행
- `tts/`: 음성 생성
- `app_bot/example_main.py`: 이전 구조를 참고하는 예제. 현재 실행 진입점은 루트 `main.py`

## 로컬 데이터

`.env`, 대화 DB, 업로드 파일, 생성된 음성은 Git에서 제외합니다. Discord 대화 DB에 필요한 `agent_db/` 폴더는 저장소에 포함합니다.

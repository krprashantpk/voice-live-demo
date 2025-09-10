import json
import os
import asyncio
import logging
from dotenv import load_dotenv
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from voice.azure_voice_live import AzureVoiceLive
from azure.core.credentials import TokenCredential
from azure.identity import AzureCliCredential

app = FastAPI(title="Azure Voice Live Backend")
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger("voice-chat")
load_dotenv()  # Load environment variables from .env file if present
# Allow all origins during development. Tighten for prod.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.get("/")
async def health():
    return {"status": "ok"}

@app.websocket("/ws/voice")
async def voice_ws(ws: WebSocket):
    await ws.accept()
    logger.debug("WebSocket connection accepted")

    try:
        # Load Azure config
        endpoint = os.environ["AZURE_VOICE_LIVE_ENDPOINT"]
        api_version = "2025-05-01-preview"
        project_name = os.environ["AI_FOUNDRY_PROJECT_NAME"]
        agent_id = os.environ["AI_FOUNDRY_AGENT_ID"]

        credential = AzureCliCredential()
        token = credential.get_token("https://ai.azure.com/.default")

        client = AzureVoiceLive(
            azure_endpoint=endpoint,
            api_version=api_version,
            token=token.token
        )

        azure_conn = client.connect(
            project_name=project_name,
            agent_id=agent_id,
            agent_access_token=token.token
        )

        # Send session config (proper envelope)
        session_config = {
            "type": "session.update",
            "session": {
                "turn_detection": {
                    "type": "azure_semantic_vad",
                    "threshold": 0.3,
                    "prefix_padding_ms": 200,
                    "silence_duration_ms": 500,
                    "end_of_utterance_detection": {
                        "model": "semantic_detection_v1",
                        "threshold": 0.01,
                        "timeout": 2,
                    },
                    
                },
                "input_audio_transcription": {
                        "model": "azure-speech",
                        "language": "en-US"
                },
                "input_audio_noise_reduction": {"type": "azure_deep_noise_suppression"},
                "input_audio_echo_cancellation": {"type": "server_echo_cancellation"},
                "voice": {
                    
                    "name": "en-US-Ava:DragonHDLatestNeural",
                    "type": "azure-standard",
                    "temperature": 0.8,
                },
            },
            "event_id": ""
        }
        azure_conn.send(json.dumps(session_config))
        logger.debug("Session config sent to Azure")

        async def browser_to_azure():
            try:
                while True:
                    msg = await ws.receive_text()
                    logger.debug(f"From browser: {msg}")
                    azure_conn.send(msg)
            except Exception as e:
                logger.error(f"browser_to_azure error: {e}", exc_info=True)

        async def azure_to_browser():
            loop = asyncio.get_event_loop()
            try:
                while True:
                    raw = await loop.run_in_executor(None, azure_conn.recv)
                    if raw:
                        await ws.send_text(raw)
            except Exception as e:
                logger.error(f"azure_to_browser error: {e}", exc_info=True)

        await asyncio.gather(browser_to_azure(), azure_to_browser())

    except WebSocketDisconnect:
        logger.info("WebSocket closed by browser")
    except Exception as e:
        logger.error(f"Unhandled exception: {e}", exc_info=True)
        try:
            await ws.send_json({"type": "server.error", "message": str(e)})
        finally:
            await ws.close(code=1011)
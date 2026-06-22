import uuid
import os
import soundfile as sf
import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Real-time Audio Streaming Server")

# Allow your web frontend to connect without security blockages
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SAMPLE_RATE = 16000
CHANNELS = 1
SUBTYPE = 'PCM_16'

@app.get("/health")
def health_check():
    return {"status": "streaming_ingestion_ready"}

def handoff_to_asr_team(final_audio_path: str):
    print(f"\n[SUCCESS] File compiled perfectly at: {final_audio_path}")

@app.websocket("/ws/v1/stream")
async def websocket_audio_stream(websocket: WebSocket):
    await websocket.accept()
    job_id = str(uuid.uuid4())
    file_path = f"stream_{job_id}.wav"
    
    print(f"\n[STREAM STARTED] Web Browser connected. Session ID: {job_id}")
    
    file_object = sf.SoundFile(
        file_path, mode='w', samplerate=SAMPLE_RATE, channels=CHANNELS, subtype=SUBTYPE
    )
    
    try:
        while True:
            # Server waits for raw binary chunks from the browser mic
            data = await websocket.receive_bytes()
            
            # Convert incoming 16-bit PCM bytes to normal floats
            audio_array = np.frombuffer(data, dtype=np.int16)
            audio_normalized = audio_array.astype(np.float32) / 32768.0
            
            file_object.write(audio_normalized)
            print(".", end="", flush=True) 
            
    except WebSocketDisconnect:
        print(f"\n[STREAM ENDED] User stopped recording in browser.")
        file_object.close()
        handoff_to_asr_team(file_path)
        
    except Exception as e:
        print(f"\n[STREAM ERROR] Interrupted: {e}")
        file_object.close()
        if os.path.exists(file_path):
            os.remove(file_path)
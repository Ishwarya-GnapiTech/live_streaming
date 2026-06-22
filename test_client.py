import asyncio
import websockets
import time

async def stream_audio_file(file_path: str, server_url: str):
    print(f"Connecting to server at {server_url}...")
    
    # Open the live WebSocket connection to your server
    async with websockets.connect(server_url) as websocket:
        print("Connected! Simulating live streaming...")
        
        # Open your sample audio file as raw bytes
        with open(file_path, "rb") as f:
            # Read a small chunk (1024 bytes is typical for live audio buffers)
            chunk = f.read(1024)
            
            while chunk:
                # Send the raw binary chunk to your FastAPI websocket endpoint
                await websocket.send(chunk)
                
                # Sleep briefly (simulate the natural speed of live human speech data)
                await asyncio.sleep(0.03) 
                
                # Grab the next chunk from the file buffer
                chunk = f.read(1024)
                
        print("\nFinished reading file. Closing stream connection.")
    # Exiting the block automatically disconnects, triggering the server's compilation handoff

if __name__ == "__main__":
    # Ensure you have a sample 16kHz .wav file named 'sample.wav' in this folder to test with!
    SAMPLE_FILE = "sample.wav" 
    SERVER_WS_URL = "ws://127.0.0.1:8000/ws/v1/stream"
    
    try:
        asyncio.run(stream_audio_file(SAMPLE_FILE, SERVER_WS_URL))
    except FileNotFoundError:
        print(f"Error: Please place a standard audio file named '{SAMPLE_FILE}' here to run the test.")
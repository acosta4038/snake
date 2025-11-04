from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from .config import BOARD_WIDTH, BOARD_HEIGHT, BASE_TICK_RATE, RANKING_FILE
from .game.engine import GameEngine
from .game.models import Direction
import asyncio, json, os

app = FastAPI(title="Snake Game API")
app.mount("/static", StaticFiles(directory="app/static"), name="static")

if not os.path.exists("app/data"):
    os.makedirs("app/data", exist_ok=True)
if not os.path.exists(RANKING_FILE):
    with open(RANKING_FILE, "w") as f:
        json.dump([], f)

@app.get("/")
async def root():
    return FileResponse("app/static/index.html")

@app.get("/ranking")
async def ranking_view():
    return FileResponse("app/static/ranking.html")

@app.get("/api/ranking")
async def get_ranking():
    with open(RANKING_FILE, "r") as f:
        data = json.load(f)
    return JSONResponse(data)

@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket, username: str = Query("Jugador"), level: int = Query(1)):
    await ws.accept()
    tick_rate = BASE_TICK_RATE * level
    engine = GameEngine(BOARD_WIDTH, BOARD_HEIGHT)

    async def receive_inputs():
        while True:
            try:
                data = await ws.receive_text()
                mapping = {
                    "ArrowUp": Direction.UP,
                    "ArrowDown": Direction.DOWN,
                    "ArrowLeft": Direction.LEFT,
                    "ArrowRight": Direction.RIGHT,
                }
                if data in mapping:
                    engine.change_direction(mapping[data])
            except WebSocketDisconnect:
                break
            except Exception:
                continue

    asyncio.create_task(receive_inputs())
    await ws.send_json({"type": "state", "payload": engine.state.to_dict()})

    try:
        while not engine.state.is_game_over:
            engine.tick()
            await ws.send_json({"type": "state", "payload": engine.state.to_dict()})
            await asyncio.sleep(1 / tick_rate)

        await ws.send_json({"type": "game_over", "payload": {"score": engine.state.score}})
        save_score(username, level, engine.state.score)
    except WebSocketDisconnect:
        print("Cliente desconectado.")

def save_score(username, level, score):
    record = {"username": username, "level": level, "score": score}
    with open(RANKING_FILE, "r") as f:
        data = json.load(f)
    data.append(record)
    data = sorted(data, key=lambda x: (x["level"], x["score"]), reverse=True)
    with open(RANKING_FILE, "w") as f:
        json.dump(data, f, indent=2)

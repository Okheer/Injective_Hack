"""
main.py — FastAPI server with WebSocket for live agent updates
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import asyncio
import json
import logging

from agent import TradingAgent
from audit import fetch_trade_logs, run_self_audit

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

agent_instance: TradingAgent | None = None
agent_task: asyncio.Task | None = None


class StartRequest(BaseModel):
    market: str = "INJ/USDT PERP"
    market_id: str = "0x06117805048354477c1d920c7565a91ae13956467332025170d55bc7404e1772"
    strategy: str = "Funding rate carry + Hurst-corrected RSI"
    size_inj: float = 0.5
    leverage: int = 2
    stop_loss_pct: float = 1.5


@app.post("/start")
async def start_agent(req: StartRequest):
    global agent_instance, agent_task
    
    if agent_instance and agent_instance.running:
        return {"status": "error", "message": "Agent already running"}
    
    agent_instance = TradingAgent(req.model_dump())
    agent_task = asyncio.create_task(agent_instance.run())
    return {"status": "agent started", "strategy": req.strategy}


@app.post("/stop")
async def stop_agent():
    global agent_instance, agent_task
    if agent_instance:
        agent_instance.running = False
        if agent_task:
            agent_task.cancel()
            agent_task = None
        return {"status": "stopped"}
    return {"status": "error", "message": "No agent running"}


@app.get("/audit")
async def audit(wallet: str, question: str = "How did my last trades perform?"):
    logs = await fetch_trade_logs(wallet)
    answer = run_self_audit(logs, question)
    return {"logs_count": len(logs), "answer": answer}


@app.get("/status")
async def get_status():
    if agent_instance:
        return agent_instance.get_state()
    return {"running": False}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    Streams live agent state to frontend:
    - current signal values (funding rate, RSI, Hurst H)
    - trade events (when a trade fires)
    """
    await websocket.accept()
    logger.info("WebSocket connected")
    try:
        while True:
            if agent_instance:
                state = agent_instance.get_state()
                await websocket.send_text(json.dumps(state))
            else:
                await websocket.send_text(json.dumps({"running": False}))
            await asyncio.sleep(1)  # push update every second
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        try:
            await websocket.close()
        except:
            pass

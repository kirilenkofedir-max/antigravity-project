from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import socketio
import structlog
from pathlib import Path

from src.config import settings
from src.brain.graph import get_graph
from src.services import history

logger = structlog.get_logger()

# Create SocketIO server
sio = socketio.AsyncServer(
    async_mode='asgi',
    cors_allowed_origins='*',
    logger=True,
    engineio_logger=True
)

# Create FastAPI app
app = FastAPI(title="Lumina Tarot WebApp")

# Wrap with SocketIO
socket_app = socketio.ASGIApp(sio, app)

# SocketIO event handlers
@sio.event
async def connect(sid, environ):
    """Handle client connection."""
    logger.info("socketio_connect", sid=sid)
    await sio.emit("connected", {"message": "Welcome to Lumina's Grimoire"}, room=sid)

@sio.event
async def disconnect(sid):
    """Handle client disconnection."""
    logger.info("socketio_disconnect", sid=sid)

@sio.event
async def request_reading(sid, data):
    """
    Handle spread selection from Mini App.
    """
    spread_type = data.get("spread", "daily")
    user_id = data.get("user_id")
    question = data.get("question", "")
    manual_cards = data.get("manual_cards")
    
    logger.info("reading_requested", sid=sid, spread=spread_type, user_id=user_id, has_manual=bool(manual_cards))
    
    try:
        import re
        from langchain_core.messages import HumanMessage
        
        # Get graph instance
        graph = await get_graph()
        config = {"configurable": {"thread_id": str(user_id)}}

        if manual_cards:
            # Manual Input Flow
            logger.info("web_manual_reading_start", user_id=user_id, cards=manual_cards)
            
            await sio.emit("reading_progress", {
                "status": "interpreting",
                "message": "🃏 Анализирую выбранные карты..."
            }, room=sid)

            # Construct prompt for manual cards
            cards_str = ", ".join(manual_cards) if isinstance(manual_cards, list) else str(manual_cards)
            prompt = f"Пользователь выбрал карты: {cards_str}. Сделай расклад '{spread_type}' только по этим картам, используя знания из энциклопедии. Названия карт выдели **жирным шрифтом**."
            
            if question:
                prompt = f"Вопрос: {question}\n{prompt}"

            # Invoke graph
            logger.info("web_graph_invoke_start", mode="manual")
            result = await graph.ainvoke({"messages": [HumanMessage(content=prompt)]}, config)
            logger.info("web_graph_invoke_end", mode="manual")

            interpretation = result["messages"][-1].content
            found_cards = manual_cards

        else:
            # Auto Draw Flow
            logger.info("web_auto_reading_start", user_id=user_id)
            
            # Progress animation
            await sio.emit("reading_progress", {"status": "shuffling", "message": "🌌 Настраиваюсь на ваши вибрации..."}, room=sid)
            await sio.sleep(1.0)
            await sio.emit("reading_progress", {"status": "drawing", "message": "🃏 Тасую колоду в тишине эфира..."}, room=sid)
            await sio.sleep(1.0)
            
            # Select prompt based on spread
            base_prompts = {
                "daily": "Вытяни одну карту дня. Опиши её энергию...",
                "three_card": "Сделай расклад на три карты...",
                "celtic_cross": "Проведи полный ритуал Кельтского Креста...",
                "love": "Сделай расклад на отношения...",
            }
            prompt_text = base_prompts.get(spread_type, base_prompts["daily"])
            if question:
                prompt_text = f"Вопрос: {question}\n{prompt_text}"

            logger.info("web_graph_invoke_start", mode="auto")
            result = await graph.ainvoke({"messages": [HumanMessage(content=prompt_text)]}, config)
            logger.info("web_graph_invoke_end", mode="auto")
            
            interpretation = result["messages"][-1].content
            
            # Extract cards
            card_matches = re.findall(r"\*\*(.*?)\*\*", interpretation)
            found_cards = [c for c in card_matches if 3 < len(c) < 50]

        # Save History (Safe Block)
        try:
            history.save_reading(int(user_id) if user_id else 0, spread_type, found_cards, interpretation)
        except Exception as db_e:
            logger.error("history_save_failed", error=str(db_e))

        # Send Response
        await sio.emit("reading_complete", {
            "spread": spread_type,
            "interpretation": interpretation,
            "cards": found_cards 
        }, room=sid)
        
        logger.info("reading_success", sid=sid)

    except Exception as e:
        logger.error("reading_critical_error", error=str(e), traceback=True)
        
        msg = "🌙 Произошла ошибка. Попробуйте снова."
        if "429" in str(e):
            msg = "🌙 Звезды перезаряжаются... Подождите минуту."
            
        await sio.emit("reading_error", {"message": msg}, room=sid)

@sio.on("request_history")
async def handle_history(sid, data):
    """Retrieve reading history for a user."""
    user_id = data.get("user_id")
    if not user_id:
        return
    
    logger.info("fetching_history", user_id=user_id)
    readings = history.get_user_history(user_id)
    await sio.emit("history_data", {"readings": readings}, room=sid)

# FastAPI routes
@app.get("/")
async def root():
    """Health check endpoint."""
    return {"status": "ok", "service": "Lumina Tarot WebApp"}

@app.get("/webapp")
async def serve_webapp():
    """Serve the Telegram Mini App HTML."""
    template_path = Path(__file__).parent / "templates" / "index.html"
    return FileResponse(template_path)

# Export the socket_app for uvicorn
# In main.py, we'll run: uvicorn.run(socket_app, ...)

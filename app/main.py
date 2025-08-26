import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from .routers.control import router as control_router
from .routers.insights import router as insights_router

app = FastAPI(title="Webull Engine Control Panel")
app.include_router(control_router)
app.include_router(insights_router)

static_dir = os.path.join(os.path.dirname(__file__), "web")
app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
from contextlib import asynccontextmanager
import asyncio
from fastapi import FastAPI
import uvicorn

from api import router as api_router
from core.services.middleware import logging_middleware, add_cors_middleware
from core.services.scheduler import task_auto_stocks_every_30_minutes

@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(task_auto_stocks_every_30_minutes())
    yield
    task.cancel()

app = FastAPI(lifespan=lifespan)

app.middleware("http")(logging_middleware)   
add_cors_middleware(app)
app.include_router(router=api_router, prefix='/api')

@app.get("/", tags=["BaseMethod"])
async def CheckConnection():
    return {"message": "User Management API"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8003, reload=True)
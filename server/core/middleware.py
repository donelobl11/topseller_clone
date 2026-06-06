# core/middleware.py
from fastapi import Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import time


async def logging_middleware(request: Request, call_next):
    start_time = time.time()
    
    try:
        response = await call_next(request)
        
        return response
        
    except Exception as e:

        
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"}
        )

def add_cors_middleware(app):
    origins = [
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "https://my-site.com",
    ]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,  # В продакшене заменить на конкретные домены
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
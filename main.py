from fastapi import FastAPI, WebSocket
from routers import pages, terminal

app = FastAPI()

app.include_router(pages.router)    # 响应请求，提供索引
app.include_router(terminal.router) # 给API提供终端

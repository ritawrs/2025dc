import asyncio, os, pty, fcntl, termios, struct, json, subprocess
from fastapi import APIRouter, WebSocket
from services import container

router = APIRouter()

# 提供API
@router.websocket("/ws/terminal")
async def terminal_ws(ws: WebSocket):
    await ws.accept()
    train_id = await container.start_iptables()
    pid, fd = pty.fork()
    if pid == 0:
        # os.execvp("bash", ["bash"]) 
        os.execvp("podman", ["podman", "exec", "-it", train_id, "/bin/bash"])
        os._exit(1) 
    loop = asyncio.get_running_loop()
    os.makedirs("data/records", exist_ok=True)
    recorder = open(f"data/records/{train_id}.rec", "ab")
    cleaned = False

    def cleanup():
        nonlocal cleaned
        if cleaned:
            return
        cleaned = True
        try:
            recorder.close()
            asyncio.create_task(asyncio.to_thread(subprocess.run, ["podman", "rm", "-f", train_id]))
            loop.remove_reader(fd)
        except Exception: pass
        try: os.close(fd)
        except OSError: pass
        try: os.kill(pid, 9)
        except ProcessLookupError: pass
        try: os.waitpid(pid, os.WNOHANG)
        except ChildProcessError: pass
        try:
            asyncio.create_task(ws.close(code=1000, reason="session ended"))
        except Exception:
            pass

    # 响应终端，处理格式
    def on_readable():
        try:
            data = os.read(fd, 4096)
        except OSError:
            data = b""
        if not data:
            cleanup()
            return
        asyncio.create_task(ws.send_bytes(data))
        recorder.write(data)
        recorder.flush()
    loop.add_reader(fd, on_readable)

    try:
        while True:
            msg = await ws.receive()
            if msg["type"] == "websocket.disconnect":
                break
            text = msg.get("text")
            if not text:
                continue
            try:
                obj = json.loads(text)
                if isinstance(obj, dict) and "cols" in obj and "rows" in obj:
                    size = struct.pack("HHHH", obj["rows"], obj["cols"], 0, 0)
                    fcntl.ioctl(fd, termios.TIOCSWINSZ, size)
                    continue
            except json.JSONDecodeError:
                pass
            try:
                os.write(fd, text.encode())
            except OSError:
                cleanup()
                break
    finally:
        cleanup()

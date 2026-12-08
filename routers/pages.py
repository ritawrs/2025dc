import json, re
from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import PlainTextResponse

router = APIRouter()
web = Jinja2Templates(directory="web")

router.mount("/static", StaticFiles(directory="web/static"), name="static")
def render(request: Request, index: str, **context):
    return web.TemplateResponse(request=request, name=index, context=context)
@router.get("/")
def index(request: Request):
    return render(request, "index.html")

@router.get("/api/history/{train_id}")
def history(train_id: str, limit: int = 10):
    raw = open(f"data/records/{train_id}.rec", "rb").read().decode("utf-8", "replace")
    blocks = raw.split("\x1b[?2004h")[1:]
    lines = []
    for b in blocks:
        parts = b.split("\x1b[?2004l", 1)
        if len(parts) < 2:
            continue
        cmd_part, out_part = parts
        cmd = re.sub(r"^.*?[#$] ", "", cmd_part)
        # cmd = re.sub(r"[\x00-\x07\x09-\x1f\x7f]", "", cmd).strip()
        out = re.sub(r"\x1b\[[0-9;?]*[a-zA-Z]", "", out_part).replace("\r", "").strip()
        if cmd:
            lines.append(json.dumps({"i": cmd, "o": out}, ensure_ascii=False))

    body = "\n".join(lines[-limit:]) + "\n"
    return PlainTextResponse(body, media_type="application/x-ndjson")

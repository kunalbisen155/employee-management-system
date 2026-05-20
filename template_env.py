from fastapi import Request
from fastapi.templating import Jinja2Templates

templates = Jinja2Templates(directory="templates")


def get_flashed_messages(request: Request):
    messages = []
    flashes = request.session.pop("_flash", [])
    for f in flashes:
        messages.append((f["category"], f["message"]))
    return messages


templates.env.globals["get_flashed_messages"] = get_flashed_messages

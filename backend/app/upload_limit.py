from starlette.exceptions import HTTPException
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.rules.config import MAX_FILE_MB

# A little more than the file limit, for the form around the file.
LARGEST_BODY = MAX_FILE_MB * 1024 * 1024 + 64 * 1024


class UploadLimit:
    """Stop reading a request as soon as it is too large.

    FastAPI reads a whole upload before it calls a route, so the route's own
    check would come too late to protect the server.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        promised = dict(scope["headers"]).get(b"content-length", b"0")
        size = int(promised) if promised.isdigit() else 0
        arrived = 0

        async def receive_within_limit() -> Message:
            nonlocal arrived
            if size > LARGEST_BODY:
                raise HTTPException(413)
            message = await receive()
            arrived += len(message.get("body", b""))
            if arrived > LARGEST_BODY:
                raise HTTPException(413)
            return message

        await self.app(scope, receive_within_limit, send)

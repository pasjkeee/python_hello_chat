from datasets import load_dataset
from fastapi import APIRouter, HTTPException, Depends
from sse_starlette import EventSourceResponse, ServerSentEvent
from sse_starlette.sse import ContentStream, Content
from starlette.requests import Request

from main.service.user_service import UserServiceDepends

chat_router = APIRouter()

def generate(d):
    for k in d:
        yield k

STREAM_DELAY = 1  # second
RETRY_TIMEOUT = 15000  # milisecond

@chat_router.post(
    "/stream",
    summary="Сообщение пользователя",
    description="Принимает сообщение пользователя и возвращает ответ."
)
async def chat_stream(user_service: UserServiceDepends, request: Request) -> EventSourceResponse:

    ds = load_dataset("wikimedia/wikipedia", "20231101.ru", split='train[:1000]').items()

    async def event_generator():
        gen = generate(ds)
        while True:
            if await request.is_disconnected():
                break

            val = next(gen)
            yield ServerSentEvent(event="next", id=val[0], retry=RETRY_TIMEOUT, data=val[1])

    return EventSourceResponse(event_generator())



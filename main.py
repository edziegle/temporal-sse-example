from typing import AsyncGenerator

import uvicorn
from fastapi import FastAPI
from redis.asyncio import Redis
from redis.asyncio.client import PubSub
from sse_starlette import EventSourceResponse
from temporalio.client import Client

app = FastAPI()


@app.get("/")
async def base() -> dict:
    return {"message": "Hello, I'm alive!"}


@app.get("/chat")
async def chat() -> EventSourceResponse:
    # please don't instantiate your temporal/redis clients like this in real code!
    client = await Client.connect("host.docker.internal:7233")
    redis_client = Redis(host="redis", port=6379)

    workflow_id = "talkative-workflow"

    channel_id = "talkative-stream"

    pubsub = redis_client.pubsub()
    await pubsub.subscribe(channel_id)

    await client.start_workflow(
        "TalkativeWorkflow",
        channel_id,
        id=workflow_id,
        task_queue="talkative-queue",
    )

    return EventSourceResponse(stream_handler(pubsub))


async def stream_handler(subscription: PubSub) -> AsyncGenerator[str, None]:
    try:
        while True:
            message = await subscription.get_message()
            if message and message["type"] == "message":
                data = message["data"].decode("utf-8")
                if data != "Done yapping!":
                    yield data
                else:
                    break
    finally:
        await subscription.unsubscribe()


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

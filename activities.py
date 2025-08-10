import asyncio
from datetime import datetime
from typing import AsyncGenerator

from faker import Faker
from redis.asyncio import Redis
from temporalio import activity


class MyActivities:
    def __init__(self, redis_client: Redis):
        self.redis_client = redis_client

    @activity.defn
    async def stream_it(self, params: tuple[str, str]) -> None:
        channel_id, message = params
        await self.redis_client.publish(channel_id, message)

    @activity.defn
    async def converse(self, params: tuple[datetime, datetime]) -> str:
        stop_after, now = params

        if now < stop_after:
            async for sentence in conversation_generator():
                return sentence

        return "Done yapping!"


async def conversation_generator() -> AsyncGenerator[str, None]:
    fake = Faker()
    for _ in range(10):
        await asyncio.sleep(1)  # simulate a slow LLM
        yield fake.sentence()

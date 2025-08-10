import asyncio

from redis.asyncio import Redis
from temporalio.client import Client
from temporalio.worker import Worker

from activities import MyActivities
from workflow import TalkativeWorkflow


async def make_worker():
    redis_client = Redis(host="redis", port=6379)
    activities = MyActivities(redis_client)

    client = await Client.connect("host.docker.internal:7233")
    worker = Worker(
        client,
        task_queue="talkative-queue",
        workflows=[TalkativeWorkflow],
        activities=[activities.stream_it, activities.converse],
    )
    await worker.run()


if __name__ == "__main__":
    asyncio.run(make_worker())

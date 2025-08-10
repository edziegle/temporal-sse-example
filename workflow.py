from datetime import timedelta

from temporalio import workflow


@workflow.defn
class TalkativeWorkflow:
    """A very talkative workflow!"""

    @workflow.run
    async def run(self, channel_id: str) -> str:
        stop_yapping_time = workflow.now() + timedelta(seconds=15)

        while True:
            now = workflow.now()

            result = await workflow.execute_activity(
                "converse",
                (stop_yapping_time, now),
                start_to_close_timeout=timedelta(seconds=60),
            )

            await workflow.execute_activity(
                "stream_it",
                (channel_id, result),
                start_to_close_timeout=timedelta(seconds=60),
            )

            if result == "Done yapping!":
                break

        return "Bye!"

import pytest

from app.services.background_sync import BackgroundSyncJob


@pytest.mark.asyncio
async def test_background_sync_job_can_start_and_stop() -> None:
    job = BackgroundSyncJob(interval_seconds=60)

    job.start()

    assert job._task is not None

    await job.stop()

    assert job._task is None

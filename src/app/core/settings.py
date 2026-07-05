import os


class Settings:
    background_sync_enabled: bool = (
        os.getenv("BACKGROUND_SYNC_ENABLED", "true").lower() == "true"
    )
    background_sync_interval_seconds: int = int(
        os.getenv("BACKGROUND_SYNC_INTERVAL_SECONDS", "1800")
    )


settings = Settings()

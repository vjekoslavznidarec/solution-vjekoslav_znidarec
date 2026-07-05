from pydantic import BaseModel


class SyncResult(BaseModel):
    total: int
    inserted: int
    skipped: int

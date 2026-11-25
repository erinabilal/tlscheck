"""Pydantic classes for request bodies and responses."""
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class ServiceCreate(BaseModel):
    host: str
    port: int = Field(default=443, ge=1, le=65535)

    @field_validator("host")
    @classmethod
    def clean_host(cls, v):
        v = v.strip().lower()
        for prefix in ("https://", "http://"):
            if v.startswith(prefix):
                v = v[len(prefix):]
        v = v.split("/")[0]
        if not v or " " in v:
            raise ValueError("host must be a hostname like example.com")
        return v


class ServiceOut(BaseModel):
    id: int
    host: str
    port: int
    created_at: str
    status: str
    days_remaining: Optional[int] = None
    last_checked: Optional[str] = None
    issues: List[str] = []

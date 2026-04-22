"""用户画像主模型"""
from datetime import datetime
from uuid import uuid4

from pydantic import BaseModel, Field


class UserProfile(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    name: str = ""

    def update(self):
        self.updated_at = datetime.now()

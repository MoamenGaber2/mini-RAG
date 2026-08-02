from pydantic import BaseModel, Field, field_validator
from typing import Optional
from bson.objectid import ObjectId 
from datetime import datetime, timezone

class Asset(BaseModel):
    id: Optional[ObjectId] = Field(None, alias="_id") # Comes from the database
    asset_project_id: ObjectId
    asset_type: str = Field(..., min_length=1)
    asset_name: str = Field(..., min_length=1)
    asset_size: int = Field(ge=0, default=None)
    asset_config: dict = Field(default=None)
    asset_pushed_at: datetime = Field(default=datetime.now(timezone.utc))

    class Config:
        arbitrary_types_allowed = True # This is because Pydantic doesn't know how to deal with ObjectId type objects
    
    @classmethod # Static method in python
    def get_indexes(cls):

        return [
            {
                "key": [
                    ("asset_project_id", 1) # 1 means ascending
                ],
                "name": "asset_project_id_index_1",
                "unique": False,
            },
            {
                "key": [
                    ("asset_project_id", 1),
                    ("asset_name", 1)
                ],
                "name": "asset_project_id_name_index_1",
                "unique": True,
            },
        ]
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from bson.objectid import ObjectId # This is the datatype of _id

class Project(BaseModel):
    id: Optional[ObjectId] = Field(None, alias="_id") # Comes from the database
    project_id: str = Field(..., min_length=1)

    @field_validator("project_id")
    @classmethod
    def validate_project_id(cls, value:str):
        if not value.isalnum():
            raise ValueError("project_id must be alphanumeric")

        return value

    class Config:
        arbitrary_types_allowed = True # This is because Pydantic doesn't know how to deal with ObjectId type objects

    @classmethod # Static method in python
    def get_indexes(cls):

        return [
            {
                "key": [
                    ("project_id", 1) # 1 means ascending
                ],
                "name": "project_id_index_1",
                "unique": True,
            }
        ]
        
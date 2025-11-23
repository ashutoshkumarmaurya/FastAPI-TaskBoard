from pydantic import BaseModel, Field
from typing import Optional

class TagCreateSchema(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    name: str = Field(..., min_length=1)

    model_config = {
        "populate_by_name": True
    }

class TagResponseSchema(BaseModel):
    id: str = Field(..., alias="_id")
    name: str

    model_config = {
        "populate_by_name": True
    }

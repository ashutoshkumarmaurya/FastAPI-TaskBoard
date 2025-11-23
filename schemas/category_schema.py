from pydantic import BaseModel, Field
from typing import Optional

class CategoryCreateSchema(BaseModel):
    id: Optional[str] = Field(None, alias="_id")  # optional
    name: str = Field(..., min_length=1)
    description: Optional[str] = None

    model_config = {
        "populate_by_name": True,
        "arbitrary_types_allowed": True
    }

class CategoryResponseSchema(BaseModel):
    id: str = Field(..., alias="_id")
    name: str
    description: Optional[str]

    model_config = {
        "populate_by_name": True,
    }
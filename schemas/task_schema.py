from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date
from .category_schema import CategoryResponseSchema
from .tag_schema import TagResponseSchema

class TaskCreateSchema(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    title: str = Field(..., min_length=1)
    description: Optional[str] = None
    due_date: Optional[date] = None 
    status: Optional[str] = Field("pending")
    deleted: Optional[bool] = Field(False)
    category_ids: Optional[List[str]] = Field(default_factory=list)
    tag_ids: Optional[List[str]] = Field(default_factory=list)

    model_config = {
        "populate_by_name": True
    }

class TaskResponseSchema(BaseModel):
    id: str = Field(..., alias="_id")
    title: str
    description: Optional[str]
    due_date: Optional[str]  # return as ISO date string "YYYY-MM-DD"
    status: str
    deleted: bool


    categories: List[CategoryResponseSchema] = [] 
    tags: List[TagResponseSchema] = []  

    model_config = {
        "populate_by_name": True
    }

class TasksListResponse(BaseModel):
    items: List[TaskResponseSchema]
    next_cursor: Optional[str] = None

    model_config = {
        "populate_by_name": True
    }

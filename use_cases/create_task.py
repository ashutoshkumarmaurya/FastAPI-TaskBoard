from typing import Optional, Dict, Any, List
from fastapi import HTTPException, status
from repositories.task_repository import TaskRepository
from repositories.relation_repository import RelationRepository

class CreateTaskUseCase:
    def __init__(self, task_repo: TaskRepository, relation_repo: RelationRepository):
        self.task_repo = task_repo
        self.relation_repo = relation_repo

    async def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        doc = {
            "title": payload["title"],
            "description": payload.get("description"),
            "status": payload.get("status", "pending"),
            "deleted": payload.get("deleted", False)
        }
        # allow manual id
        if payload.get("_id"):
            existing = await self.task_repo.find_by_id(payload["_id"])
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="id already exists"
                )
            doc["_id"] = payload["_id"]

        # due_date may be a date object
        if payload.get("due_date") is not None:
            doc["due_date"] = payload["due_date"]

        saved = await self.task_repo.create(doc)

        # create relations
        for cid in payload.get("category_ids", []):
            await self.relation_repo.add_task_category(saved["_id"], cid)
        for tid in payload.get("tag_ids", []):
            await self.relation_repo.add_task_tag(saved["_id"], tid)

        return saved

    async def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        return await self.task_repo.find_by_id(task_id)

    async def add_category(self, task_id: str, category_id: str):
        return await self.relation_repo.add_task_category(task_id, category_id)

    async def remove_category(self, task_id: str, category_id: str):
        return await self.relation_repo.delete_task_category(task_id, category_id)

    async def add_tag(self, task_id: str, tag_id: str):
        return await self.relation_repo.add_task_tag(task_id, tag_id)

    async def remove_tag(self, task_id: str, tag_id: str):
        return await self.relation_repo.delete_task_tag(task_id, tag_id)

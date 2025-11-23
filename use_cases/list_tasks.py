from typing import Optional, Dict, Any, List
from repositories.task_repository import TaskRepository
from repositories.relation_repository import RelationRepository
from utils.pagination import encode_cursor, decode_cursor

class ListTasksUseCase:
    def __init__(self, task_repo: TaskRepository, relation_repo: RelationRepository):
        self.task_repo = task_repo
        self.relation_repo = relation_repo
    
    
    # ----------------------------
    # GET SINGLE TASK WITH TAGS & CATEGORIES
    # ----------------------------
    async def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        task = await self.task_repo.find_by_id(task_id)
        if not task:
            return None

        # Attach categories and tags
        task["categories"] = await self.relation_repo.get_categories_for_task(task["_id"])
        task["tags"] = await self.relation_repo.get_tags_for_task(task["_id"])

        return task
    
    async def execute(
        self,
        limit: int = 20,
        cursor: Optional[str] = None,
        category_id: Optional[str] = None,
        tag_id: Optional[str] = None
    ) -> Dict[str, Any]:

        query: Dict[str, Any] = {"deleted": False}
        filtered_task_ids: Optional[List[str]] = None



        # ----------------------------
        # Filter: Category
        # ----------------------------
        if category_id:
            category_rel = await self.relation_repo.get_tasks_by_category(category_id)
            cat_task_ids = [r["task_id"] for r in category_rel]

            if not cat_task_ids:
                return {"items": [], "next_cursor": None}

            filtered_task_ids = cat_task_ids

        # ----------------------------
        # Filter: Tag
        # ----------------------------
        if tag_id:
            tag_rel = await self.relation_repo.get_tasks_by_tag(tag_id)
            tag_task_ids = [r["task_id"] for r in tag_rel]

            if not tag_task_ids:
                return {"items": [], "next_cursor": None}

            # If category filter was applied, intersect both lists
            if filtered_task_ids is not None:
                filtered_task_ids = [tid for tid in filtered_task_ids if tid in tag_task_ids]

                if not filtered_task_ids:
                    return {"items": [], "next_cursor": None}

            else:
                filtered_task_ids = tag_task_ids

        # If any filter applied, add `_id` query
        if filtered_task_ids is not None:
            query["_id"] = {"$in": filtered_task_ids}

        # ----------------------------
        # Pagination Cursor Handling
        # ----------------------------
        raw_cursor = decode_cursor(cursor)

        result = await self.task_repo.find(
            query=query,
            cursor=raw_cursor,
            limit=limit
        )


        items = result.get("items", [])

    
        # ----------------------
        # Attach categories and tags for each task
        # ----------------------
        for task in items:
            task["categories"] = await self.relation_repo.get_categories_for_task(task["_id"])
            task["tags"] = await self.relation_repo.get_tags_for_task(task["_id"])


        # Encode next cursor for API usage
        if result.get("next_cursor"):
            result["next_cursor"] = encode_cursor(result["next_cursor"])

        return result
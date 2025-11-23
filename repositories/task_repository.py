from typing import Any, Dict, List, Optional
from bson import ObjectId
from datetime import datetime, date

class TaskRepository:
    COLLECTION = "tasks"

    def __init__(self, db):
        self.db = db
        self.col = self.db[self.COLLECTION]

    # ---------------------------------------------------
    # Dual-ID Handler 
    # ---------------------------------------------------
    def _normalize_id(self, _id: Optional[str]):
        """
        - If None → allow Mongo to auto-generate ObjectId
        - If 24-char → attempt ObjectId conversion
        - Else → treat as custom string ID (e.g. 't101')
        """
        if _id is None:
            return None

        if isinstance(_id, str) and len(_id) == 24:
            try:
                return ObjectId(_id)
            except:
                return _id  # not valid -> keep custom

        return _id  # custom ID

    # ---------------------------------------------------
    # Helpers: Convert ObjectId -> string
    # ---------------------------------------------------
    def _to_str_id(self, doc: Dict[str, Any]) -> Dict[str, Any]:
        if doc and "_id" in doc:
            doc["_id"] = str(doc["_id"])
        # convert due_date datetime -> YYYY-MM-DD string if present
        if doc and "due_date" in doc and isinstance(doc["due_date"], (datetime, )):
            doc["due_date"] = doc["due_date"].date().isoformat()
        return doc

    def _to_str_list(self, docs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [self._to_str_id(d) for d in docs]

    # ---------------------------------------------------
    # CREATE TASK
    # ---------------------------------------------------
    async def create(self, doc: Dict[str, Any]) -> Dict[str, Any]:

        normalized_id = self._normalize_id(doc.get("_id"))

        # User provided custom ID → set it manually
        if normalized_id is not None:
            doc["_id"] = normalized_id

        if isinstance(doc.get("due_date"), date) and not isinstance(doc.get("due_date"), datetime):
            doc["due_date"] = datetime.combine(doc["due_date"], datetime.min.time())

        res = await self.col.insert_one(doc)

        # Mongo auto-generated ID
        if normalized_id is None:
            doc["_id"] = str(res.inserted_id)
        else:
            doc["_id"] = str(normalized_id)

        return self._to_str_id(doc)

    # ---------------------------------------------------
    # FIND WITH PAGINATION
    # ---------------------------------------------------
    async def find(self, query: Dict[str, Any], cursor: Optional[str] = None, sort_field: str = "_id", limit: int = 20):
        cursor = (
            self.col
            .find(query)
            .sort(sort_field, 1)
            .limit(limit + 1)
        )
        docs = await cursor.to_list(length=limit + 1)
        items = self._to_str_list(docs)
    
        next_cursor = None
        if len(items) > limit:
            last = items[-1]
            next_cursor = last["_id"]
            items = items[:-1]

        return {"items": items, "next_cursor": next_cursor}

    # ---------------------------------------------------
    # GET BY ID (manual + ObjectId support)
    # ---------------------------------------------------
    async def find_by_id(self, task_id: str) -> Optional[Dict[str, Any]]:
        normalized = self._normalize_id(task_id)
        doc = await self.col.find_one({"_id": normalized})
        return self._to_str_id(doc) if doc else None

    # ---------------------------------------------------
    # UPDATE STATUS
    # ---------------------------------------------------
    async def update_status(self, task_id: str, status: str) -> Optional[Dict[str, Any]]:
        normalized = self._normalize_id(task_id)
        await self.col.update_one({"_id": normalized}, {"$set": {"status": status}})
        return await self.find_by_id(task_id)

    # ---------------------------------------------------
    # SOFT DELETE
    # ---------------------------------------------------
    async def soft_delete(self, task_id: str) -> bool:
        normalized = self._normalize_id(task_id)
        result = await self.col.update_one(
            {"_id": normalized},
            {"$set": {"deleted": True}}
        )
        return result.modified_count > 0

from typing import Dict, Any, List, Optional
from bson import ObjectId


class RelationRepository:
    TASK_CATEGORY_COLLECTION = "task_categories"
    TASK_TAG_COLLECTION = "task_tags"

    def __init__(self, db):
        self.db = db
        self.tc_col = self.db[self.TASK_CATEGORY_COLLECTION]
        self.tt_col = self.db[self.TASK_TAG_COLLECTION]

    # -------------------------------------------------------
    # Normalize ID (custom string or ObjectId)
    # -------------------------------------------------------
    def _normalize_id(self, _id: Optional[str]):
        if not _id:
            return None
        if isinstance(_id, str) and len(_id) == 24:
            try:
                return ObjectId(_id)
            except:
                return _id
        return _id

    # -------------------------------------------------------
    # Convert _id and relation IDs to string
    # -------------------------------------------------------
    def _str_id(self, doc: Dict[str, Any]):
        if not doc:
            return None
        for key in ["_id", "task_id", "category_id", "tag_id"]:
            if key in doc:
                doc[key] = str(doc[key])
        return doc

    def _str_list(self, docs: List[Dict[str, Any]]):
        return [self._str_id(d) for d in docs]

    # -------------------------------------------------------
    # Add Relations
    # -------------------------------------------------------
    async def add_task_category(self, task_id: str, category_id: str):
        doc = {"task_id": self._normalize_id(task_id), "category_id": self._normalize_id(category_id)}
        res = await self.tc_col.insert_one(doc)
        saved = await self.tc_col.find_one({"_id": res.inserted_id})
        return self._str_id(saved)

    async def add_task_tag(self, task_id: str, tag_id: str):
        doc = {"task_id": self._normalize_id(task_id), "tag_id": self._normalize_id(tag_id)}
        res = await self.tt_col.insert_one(doc)
        saved = await self.tt_col.find_one({"_id": res.inserted_id})
        return self._str_id(saved)

    # -------------------------------------------------------
    # Fetch full categories/tags for a task
    # -------------------------------------------------------
    async def get_categories_for_task(self, task_id: str) -> List[Dict[str, Any]]:
        rels = await self.tc_col.find({"task_id": self._normalize_id(task_id)}).to_list(None)
        categories = []
        for rel in rels:
            cat = await self.db["categories"].find_one({"_id": self._normalize_id(rel["category_id"])})
            if cat:
                cat["_id"] = str(cat["_id"])
                categories.append(cat)
        return categories

    async def get_tags_for_task(self, task_id: str) -> List[Dict[str, Any]]:
        rels = await self.tt_col.find({"task_id": self._normalize_id(task_id)}).to_list(None)
        tags = []
        for rel in rels:
            tag = await self.db["tags"].find_one({"_id": self._normalize_id(rel["tag_id"])})
            if tag:
                tag["_id"] = str(tag["_id"])
                tags.append(tag)
        return tags

    # -------------------------------------------------------
    # Reverse Lookup: Get tasks by category/tag
    # -------------------------------------------------------
    async def get_tasks_by_category(self, category_id: str):
        normalized = self._normalize_id(category_id)
        rels = await self.tc_col.find({"category_id": normalized}).to_list(None)
        return self._str_list(rels)

    async def get_tasks_by_tag(self, tag_id: str):
        normalized = self._normalize_id(tag_id)
        rels = await self.tt_col.find({"tag_id": normalized}).to_list(None)
        return self._str_list(rels)

    # -------------------------------------------------------
    # Delete Relations
    # -------------------------------------------------------
    async def delete_task_category(self, task_id: str, category_id: str):
        query = {"task_id": self._normalize_id(task_id), "category_id": self._normalize_id(category_id)}
        result = await self.tc_col.delete_one(query)
        return result.deleted_count > 0

    async def delete_task_tag(self, task_id: str, tag_id: str):
        query = {"task_id": self._normalize_id(task_id), "tag_id": self._normalize_id(tag_id)}
        result = await self.tt_col.delete_one(query)
        return result.deleted_count > 0

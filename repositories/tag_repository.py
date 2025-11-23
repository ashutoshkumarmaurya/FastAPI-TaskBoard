from typing import Dict, Any, List, Optional
from bson import ObjectId

class TagRepository:
    COLLECTION = "tags"

    def __init__(self, db):
        self.db = db
        self.col = self.db[self.COLLECTION]

    # --------------------------------------------
    # ID NORMALIZER 
    # --------------------------------------------
    def _normalize_id(self, _id: Optional[str]):
        """
        - If _id is None → Mongo will auto-generate ObjectId
        - If _id is 24-character hex → convert into ObjectId
        - Otherwise treat raw string as custom ID
        """
        if _id is None:
            return None

        if isinstance(_id, str) and len(_id) == 24:
            try:
                return ObjectId(_id)
            except:
                return _id  # invalid ObjectId → custom ID

        return _id  # custom ID

    # --------------------------------------------
    # CONVERT DB DOC TO STRING ID
    # --------------------------------------------
    def _to_str_id(self, doc: Dict[str, Any]):
        if doc and "_id" in doc:
            doc["_id"] = str(doc["_id"])
        return doc

    def _to_str_list(self, docs: List[Dict[str, Any]]):
        return [self._to_str_id(d) for d in docs]

    # --------------------------------------------
    # CREATE TAG
    # --------------------------------------------
    async def create(self, doc: Dict[str, Any]):
        normalized_id = self._normalize_id(doc.get("_id"))

        if normalized_id is not None:
            doc["_id"] = normalized_id  # manual ID

        res = await self.col.insert_one(doc)

        # Mongo auto-generated ID → convert to str
        if normalized_id is None:
            doc["_id"] = str(res.inserted_id)
        else:
            doc["_id"] = str(normalized_id)

        return doc

    # --------------------------------------------
    # GET BY ID
    # --------------------------------------------
    async def get_by_id(self, tag_id: str):
        normalized = self._normalize_id(tag_id)

        doc = await self.col.find_one({"_id": normalized})
        return self._to_str_id(doc)

    # --------------------------------------------
    # LIST ALL
    # --------------------------------------------
    async def get_all(self):
        # cursor = self.col.find({}).sort("name", 1)
        cursor = self.col.find({})
        docs = await cursor.to_list(None)
        return self._to_str_list(docs)

    # --------------------------------------------
    # DELETE TAG
    # --------------------------------------------
    async def delete(self, tag_id: str):
        normalized = self._normalize_id(tag_id) if id else None

        result = await self.col.delete_one({"_id": normalized})
        return result.deleted_count > 0

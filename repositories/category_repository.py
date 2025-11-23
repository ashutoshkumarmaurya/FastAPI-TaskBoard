from bson import ObjectId
from typing import Dict, Any, Optional, List

class CategoryRepository:
    COLLECTION = "categories"

    def __init__(self, db):
        self.db = db
        self.col = self.db[self.COLLECTION]

    # --------------------------------------------
    # ID NORMALIZER (single reusable function)
    # --------------------------------------------
    def _normalize_id(self, _id: Optional[str]):
        """
        - If _id is None → returns None (Mongo will auto-generate)
        - If _id is a 24-char hex → convert to ObjectId
        - Otherwise return the string (custom ID)
        """
        if _id is None:
            return None

        # Try converting to ObjectId
        if isinstance(_id, str) and len(_id) == 24:
            try:
                return ObjectId(_id)
            except:
                return _id  # not a valid ObjectId → treat as custom

        return _id  # custom string ID (e.g. "c101")

    # --------------------------------------------
    # CREATE CATEGORY
    # --------------------------------------------
    async def create(self, doc: dict):
        normalized_id = self._normalize_id(doc.get("_id"))

        # If user gave a custom ID → override Mongo's ID
        if normalized_id is not None:
            doc["_id"] = normalized_id

        result = await self.col.insert_one(doc)

        # If Mongo generated the ID → convert to string
        if normalized_id is None:
            doc["_id"] = str(result.inserted_id)
        else:
            doc["_id"] = str(doc["_id"])

        return doc

    # --------------------------------------------
    # GET BY ID
    # --------------------------------------------
    async def get_by_id(self, category_id: str):
        normalized_id = self._normalize_id(category_id)

        doc = await self.col.find_one({"_id": normalized_id})
        if doc:
            doc["_id"] = str(doc["_id"])
        return doc

    # --------------------------------------------
    # GET ALL
    # --------------------------------------------
    async def get_all(self) -> List[Dict[str, Any]]:
        cursor = self.col.find({})
        docs = await cursor.to_list(None)

        final_docs = []
        for d in docs:
            d["_id"] = str(d["_id"])
            final_docs.append(d)

        return final_docs
    
    async def delete(self, id: str):
        """
        Delete a category by its ID.
        Works for both manual string IDs (c100, c101)
        and auto ObjectId generated IDs.
        """

        # Try ObjectId first; if fails → use raw string id
        query = {"_id": ObjectId(id)} if ObjectId.is_valid(id) else {"_id": id}

        result = await self.col.delete_one(query)

        return result.deleted_count > 0

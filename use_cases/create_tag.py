from repositories.tag_repository import TagRepository

class CreateTagUseCase:
    def __init__(self, tag_repo: TagRepository):
        self.tag_repo = tag_repo

    # ---------------------------
    # CREATE TAG
    # ---------------------------
    async def execute(self, payload: dict):
        doc = {
            "name": payload["name"]
        }

        # Manual custom ID support (e.g., "tg101")
        if payload.get("_id"):
            doc["_id"] = payload["_id"]

        return await self.tag_repo.create(doc)

    # ---------------------------
    # GET ALL TAGS
    # ---------------------------
    async def get_all(self):
        return await self.tag_repo.get_all()

    # ---------------------------
    # GET TAG BY ID
    # ---------------------------
    async def get_by_id(self, tag_id: str):
        return await self.tag_repo.get_by_id(tag_id)

    # ---------------------------
    # DELETE TAG
    # ---------------------------
    async def delete(self, tag_id: str):
        deleted = await self.tag_repo.delete(tag_id)

        if not deleted:
            raise ValueError("Tag not found")

        return {"message": "Tag deleted successfully"}

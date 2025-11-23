from repositories.category_repository import CategoryRepository

class CreateCategoryUseCase:
    def __init__(self, category_repo: CategoryRepository):
        self.category_repo = category_repo

    async def execute(self, payload: dict):
        doc = {
            "name": payload["name"],
                "description": payload.get("description")
        }
        if payload.get("_id"):     # user entered manual _id
            doc["_id"] = payload["_id"]

        return await self.category_repo.create(doc)
    

    # GET ALL
    async def get_all(self):
        return await self.category_repo.get_all()

    # GET BY ID
    async def get_by_id(self, category_id: str):
        return await self.category_repo.get_by_id(category_id)
    
    async def delete(self, category_id: str):
        deleted = await self.category_repo.delete(category_id)
        if not deleted:
            raise ValueError("Category not found")
        return {"message": "Category deleted successfully"}

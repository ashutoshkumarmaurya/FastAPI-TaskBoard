from fastapi import APIRouter, Request, Depends, HTTPException
from schemas.category_schema import CategoryCreateSchema, CategoryResponseSchema
from use_cases.create_category import CreateCategoryUseCase

router = APIRouter(prefix="/categories", tags=["categories"])

def get_create_category_uc(request: Request) -> CreateCategoryUseCase:
    return request.app.state.container.resolve(CreateCategoryUseCase)

@router.get("/", response_model=list[CategoryResponseSchema])
async def get_categories(repo: CreateCategoryUseCase = Depends(get_create_category_uc)):
    return await repo.get_all()

@router.post("/create", response_model=CategoryResponseSchema)
async def create_category(payload: CategoryCreateSchema, uc: CreateCategoryUseCase = Depends(get_create_category_uc)):
    return await uc.execute(payload.model_dump(by_alias= True))


@router.get("/{category_id}", response_model=CategoryResponseSchema)
async def get_category(category_id: str, repo: CreateCategoryUseCase = Depends(get_create_category_uc)):
    result = await repo.get_by_id(category_id)
    if not result:
        raise HTTPException(404, "Category not found")
    return result

@router.delete("/{category_id}", response_model=dict)
async def delete_category(category_id: str, repo: CreateCategoryUseCase = Depends(get_create_category_uc)):
    result = await repo.get_by_id(category_id)
    if not result:
        raise HTTPException(404, "Category not found")
    deleted = await repo.delete(category_id)
    return deleted
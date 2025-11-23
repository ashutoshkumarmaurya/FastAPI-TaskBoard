from fastapi import APIRouter, Request, Depends, HTTPException
from schemas.tag_schema import TagCreateSchema, TagResponseSchema
from use_cases.create_tag import CreateTagUseCase  

router = APIRouter(prefix="/tags", tags=["tags"])

def get_tag_uc(request: Request) -> CreateTagUseCase:
    return request.app.state.container.resolve(CreateTagUseCase)


# -----------------------------------------
# GET ALL TAGS
# -----------------------------------------
@router.get("/", response_model=list[TagResponseSchema])
async def get_tags(uc: CreateTagUseCase = Depends(get_tag_uc)):
    return await uc.get_all()


# -----------------------------------------
# CREATE TAG
# -----------------------------------------
@router.post("/create", response_model=TagResponseSchema)
async def create_tag(
    payload: TagCreateSchema,
    uc: CreateTagUseCase = Depends(get_tag_uc)
):
    result = await uc.execute(payload.model_dump(by_alias=True))
    return TagResponseSchema(**result)


# -----------------------------------------
# GET TAG BY ID
# -----------------------------------------
@router.get("/{tag_id}", response_model=TagResponseSchema)
async def get_tag(tag_id: str, uc: CreateTagUseCase = Depends(get_tag_uc)):
    result = await uc.get_by_id(tag_id)
    if not result:
        raise HTTPException(404, "Tag not found")
    return result


# -----------------------------------------
# DELETE TAG
# -----------------------------------------
@router.delete("/{tag_id}", response_model=dict)
async def delete_tag(tag_id: str, uc: CreateTagUseCase = Depends(get_tag_uc)):
    result = await uc.get_by_id(tag_id)
    if not result:
        raise HTTPException(404, "Tag not found")
    
    deleted = await uc.delete(tag_id)
    return deleted

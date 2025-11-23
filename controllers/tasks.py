from fastapi import APIRouter, Request, Depends, Query, Path, HTTPException
from typing import Optional
from schemas.task_schema import TaskCreateSchema, TaskResponseSchema, TasksListResponse
from use_cases.create_task import CreateTaskUseCase
from use_cases.list_tasks import ListTasksUseCase
from use_cases.update_task_status import UpdateTaskStatusUseCase
from use_cases.delete_task import DeleteTaskUseCase

router = APIRouter(prefix="/tasks", tags=["tasks"])

def get_create_task_uc(request: Request) -> CreateTaskUseCase:
    return request.app.state.container.resolve(CreateTaskUseCase)

def get_list_tasks_uc(request: Request) -> ListTasksUseCase:
    return request.app.state.container.resolve(ListTasksUseCase)

def get_update_status_uc(request: Request) -> UpdateTaskStatusUseCase:
    return request.app.state.container.resolve(UpdateTaskStatusUseCase)

def get_delete_task_uc(request: Request) -> DeleteTaskUseCase:
    return request.app.state.container.resolve(DeleteTaskUseCase)

@router.post("/", response_model=TaskResponseSchema)
async def create_task(payload: TaskCreateSchema, uc: CreateTaskUseCase = Depends(get_create_task_uc)):
    task = await uc.execute(payload.model_dump(by_alias=True))
    return task

@router.get("/", response_model=TasksListResponse)
async def list_tasks(
    limit: int = Query(20, gt=0, le=100),
    cursor: Optional[str] = Query(None),
    category_id: Optional[str] = Query(None),
    tag_id: Optional[str] = Query(None),
    uc: ListTasksUseCase = Depends(get_list_tasks_uc)
):
    
    items = await uc.execute(
        cursor=cursor,
        limit=limit,
        category_id=category_id,
        tag_id=tag_id
    )
    return items
# ---------------------------------------------------
# GET SINGLE TASK (optional)
# ---------------------------------------------------
@router.get("/{task_id}", response_model=TaskResponseSchema)
async def get_task(task_id: str, uc: ListTasksUseCase = Depends(get_list_tasks_uc)):
    return await uc.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.patch("/{task_id}/status")
async def update_status(task_id: str = Path(...), status: str = Query(...), uc: UpdateTaskStatusUseCase = Depends(get_update_status_uc)):
    result = await uc.execute(task_id, status)
    if not result:
        raise HTTPException(status_code=404, detail="Task not found")
    return result

@router.delete("/{task_id}")
async def delete_task(task_id: str = Path(...), uc: DeleteTaskUseCase = Depends(get_delete_task_uc)):
    success = await uc.execute(task_id)
    if not success:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"message": "Task deleted successfully"}

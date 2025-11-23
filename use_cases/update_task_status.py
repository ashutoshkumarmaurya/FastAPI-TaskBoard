# use_cases/update_task_status.py
from repositories.task_repository import TaskRepository

class UpdateTaskStatusUseCase:
    def __init__(self, task_repo: TaskRepository):
        self.task_repo = task_repo

    async def execute(self, task_id: str, status: str):
        return await self.task_repo.update_status(task_id, status)

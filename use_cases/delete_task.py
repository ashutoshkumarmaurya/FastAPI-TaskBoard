from repositories.task_repository import TaskRepository

class DeleteTaskUseCase:
    def __init__(self, task_repo: TaskRepository):
        self.task_repo = task_repo

    async def execute(self, task_id: str):
        """
        Soft Delete the Task:
        - Marks deleted = True
        """

        updated = await self.task_repo.soft_delete(task_id)

        if not updated:
            raise ValueError(f"Task with id {task_id} not found.")

        return {"message": "Task deleted successfully"}

from punq import Container
from database import get_db

# repositories
from repositories.task_repository import TaskRepository
from repositories.category_repository import CategoryRepository
from repositories.tag_repository import TagRepository
from repositories.relation_repository import RelationRepository

# use-cases
from use_cases.create_category import CreateCategoryUseCase
from use_cases.create_tag import CreateTagUseCase
from use_cases.create_task import CreateTaskUseCase
from use_cases.list_tasks import ListTasksUseCase
from use_cases.update_task_status import UpdateTaskStatusUseCase
from use_cases.delete_task import DeleteTaskUseCase

def create_container() -> Container:
    c = Container()

    db = get_db()

    # register db for DI
    c.register("db", instance=db)

    # repository registrations with constructor kwargs
    c.register(CategoryRepository, factory=lambda: CategoryRepository(db))
    c.register(TagRepository, factory=lambda: TagRepository(db))
    c.register(TaskRepository, factory=lambda: TaskRepository(db))
    c.register(RelationRepository, factory=lambda: RelationRepository(db))

    # use-cases
    c.register(CreateCategoryUseCase)
    c.register(CreateTagUseCase)
    c.register(CreateTaskUseCase)
    c.register(ListTasksUseCase)
    c.register(UpdateTaskStatusUseCase)
    c.register(DeleteTaskUseCase)

    return c


container = create_container()

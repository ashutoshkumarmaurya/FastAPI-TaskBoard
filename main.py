from fastapi import FastAPI
from container import container

from controllers.categories import router as categories_router
from controllers.tags import router as tags_router
from controllers.tasks import router as tasks_router

app = FastAPI(title="FastAPI Taskboard")

# Routers
app.include_router(categories_router)
app.include_router(tags_router)
app.include_router(tasks_router)

# Give container to routes (if needed)
app.state.container = container

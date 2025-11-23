Create virtualenv, install requirements
2. Set env vars: MONGO_URI (default mongodb://localhost:27017), DB_NAME (default taskboard_db)
3. uvicorn main:app --reload


This project demonstrates a TaskBoard API with relationship collections for categories and tags.
# create_db.py
import asyncio
from models import init_orm

if __name__ == "__main__":
    asyncio.run(init_orm())
    print("Миграция завершена — таблицы созданы.")

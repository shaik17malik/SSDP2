import logging
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from mongomock_motor import AsyncMongoMockClient

from app.core.config import settings

logger = logging.getLogger("ssdp.database")


class DatabaseManager:
    client: Optional[AsyncIOMotorClient] = None
    db: Optional[AsyncIOMotorDatabase] = None
    using_mock: bool = False


db_manager = DatabaseManager()


async def ensure_indexes(db: AsyncIOMotorDatabase) -> None:
    await db.users.create_index("email", unique=True)
    await db.users.create_index("usn", unique=True, sparse=True)
    await db.users.create_index("username", unique=True, sparse=True)
    await db.institutes.create_index("name", unique=True)
    await db.institutes.create_index("code", unique=True)

    await db.sections.create_index("slug", unique=True)
    await db.modules.create_index("section")
    await db.modules.create_index("slug", unique=True)
    await db.module_progress.create_index([("user_id", 1), ("module_id", 1)], unique=True)
    await db.practice_attempts.create_index([("user_id", 1), ("module_id", 1), ("created_at", -1)])

    await db.homework_assignments.create_index([("module_id", 1), ("due_date", 1)])
    await db.homework_submissions.create_index([("user_id", 1), ("homework_id", 1)], unique=True)

    await db.question_bank.create_index([("section", 1), ("module_name", 1), ("difficulty", 1)])
    await db.assessments.create_index("category", unique=True)
    await db.assessment_attempts.create_index([("user_id", 1), ("assessment_id", 1), ("created_at", -1)])

    await db.points_ledger.create_index([("user_id", 1), ("event_key", 1)], unique=True)
    await db.notifications.create_index([("user_id", 1), ("created_at", -1)])
    await db.faculty_assignments.create_index([("student_id", 1)], unique=True)
    await db.audit_logs.create_index([("created_at", -1)])


async def connect_db() -> AsyncIOMotorDatabase:
    if db_manager.db is not None:
        return db_manager.db

    try:
        client = AsyncIOMotorClient(
            settings.MONGODB_URI,
            serverSelectionTimeoutMS=1500,
            connectTimeoutMS=1500,
        )
        await client.admin.command("ping")
        db_manager.client = client
        db_manager.db = client[settings.MONGODB_DB_NAME]
        db_manager.using_mock = False
        logger.info("Connected to MongoDB at %s", settings.MONGODB_URI)
    except Exception as exc:
        logger.warning("MongoDB unavailable (%s); falling back to mongomock-motor.", exc)
        mock_client = AsyncMongoMockClient()
        db_manager.client = mock_client
        db_manager.db = mock_client[settings.MONGODB_DB_NAME]
        db_manager.using_mock = True

    await ensure_indexes(db_manager.db)
    return db_manager.db


async def close_db() -> None:
    if db_manager.client is not None:
        try:
            db_manager.client.close()
        except Exception:
            pass
    db_manager.client = None
    db_manager.db = None


def get_db() -> AsyncIOMotorDatabase:
    if db_manager.db is None:
        raise RuntimeError("Database is not initialized.")
    return db_manager.db

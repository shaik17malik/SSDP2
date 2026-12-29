import asyncio
from datetime import datetime, timezone
from getpass import getpass
from pathlib import Path
import sys

SERVER_DIR = Path(__file__).resolve().parents[1]
if str(SERVER_DIR) not in sys.path:
    sys.path.insert(0, str(SERVER_DIR))

from app.core.database import close_db, connect_db, get_db  # noqa: E402
from app.core.security import hash_password  # noqa: E402


async def create_admin_interactive():
    await connect_db()
    db = get_db()
    full_name = input("Admin Full Name: ").strip()
    email = input("Admin Email: ").strip().lower()
    password = getpass("Admin Password (min 8 chars): ")
    if len(password) < 8:
        print("Password must be at least 8 characters.")
        await close_db()
        return

    existing = await db.users.find_one({"email": email})
    if existing:
        print(f"Account {email} already exists.")
        await close_db()
        return

    now = datetime.now(timezone.utc)
    await db.users.insert_one(
        {
            "full_name": full_name,
            "email": email,
            "password_hash": await hash_password(password),
            "role": "admin",
            "department": "Administration",
            "is_active": True,
            "created_at": now,
            "updated_at": now,
        }
    )
    print(f"Created admin user: {email}")
    await close_db()


if __name__ == "__main__":
    asyncio.run(create_admin_interactive())

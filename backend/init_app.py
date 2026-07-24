from db.session import db_manager
import asyncio

async def main():
    print("Initializing Database...")
    db_manager.init_db()
    
    print("Initialization Complete. (Knowledge is loaded in-memory on import.)")

if __name__ == "__main__":
    asyncio.run(main())

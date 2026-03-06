"""Test script to verify sync() - the full ETL pipeline."""

import asyncio
import sys
from pathlib import Path

# Add the src directory to the Python path
src_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(src_dir))

from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import SQLModel, create_engine, select
from sqlalchemy.ext.asyncio import create_async_engine

from app.etl import sync
from app.settings import settings
from app.models.interaction import InteractionLog


async def test_sync():
    """Test the full ETL sync pipeline."""
    print(f"Connecting to database: {settings.db_name}@{settings.db_host}")
    
    # Create async engine
    database_url = (
        f"postgresql+asyncpg://{settings.db_user}:{settings.db_password}"
        f"@{settings.db_host}:{settings.db_port}/{settings.db_name}"
    )
    engine = create_async_engine(database_url, echo=False)
    
    try:
        # Create tables if they don't exist
        async with engine.begin() as conn:
            await conn.run_sync(SQLModel.metadata.create_all)
        
        async with AsyncSession(engine) as session:
            # Count existing interactions before sync
            existing = await session.exec(select(InteractionLog))
            total_before = len(existing.all())
            print(f"Interactions in DB before sync: {total_before}")
            
            # Run the full ETL sync pipeline
            print("\n--- Running full ETL sync pipeline ---")
            result = await sync(session)
            print(f"✓ Sync completed!")
            print(f"  - New records: {result['new_records']}")
            print(f"  - Total records: {result['total_records']}")
            
            # Run sync again to test incremental sync
            print("\n--- Running sync again (incremental) ---")
            result2 = await sync(session)
            print(f"✓ Incremental sync completed!")
            print(f"  - New records: {result2['new_records']} (should be 0)")
            print(f"  - Total records: {result2['total_records']}")
            
            if result2['new_records'] == 0:
                print("✓ Incremental sync test passed!")
            else:
                print(f"✗ Incremental sync may have found new data from API")
        
        return True
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        raise
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(test_sync())

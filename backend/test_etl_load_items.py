"""Test script to verify load_items() implementation."""

import asyncio
import sys
from pathlib import Path

# Add the src directory to the Python path
src_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(src_dir))

from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import SQLModel, create_engine, select
from sqlalchemy.ext.asyncio import create_async_engine

from app.etl import fetch_items, load_items
from app.settings import settings
from app.models.item import ItemRecord


async def test_load_items():
    """Test loading items into the database."""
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
            # Fetch items from API
            print("\n--- Fetching items from API ---")
            items = await fetch_items()
            print(f"✓ Fetched {len(items)} items")
            
            # Count existing items before load
            existing_count = await session.exec(select(ItemRecord))
            total_before = len(existing_count.all())
            print(f"Items in DB before load: {total_before}")
            
            # Load items into database
            print("\n--- Loading items into database ---")
            new_count = await load_items(items, session)
            print(f"✓ Created {new_count} new items")
            
            # Count items after load
            all_items = await session.exec(select(ItemRecord))
            total_after = len(all_items.all())
            print(f"Items in DB after load: {total_after}")
            
            # Show sample items
            print("\nSample items in database:")
            sample = all_items.all()[:5]
            for item in sample:
                print(f"  - [{item.type}] {item.title} (id={item.id}, parent_id={item.parent_id})")
            
            # Test idempotency - run load again
            print("\n--- Testing idempotency (loading again) ---")
            new_count_2 = await load_items(items, session)
            print(f"✓ Created {new_count_2} new items (should be 0)")
            
            if new_count_2 == 0:
                print("✓ Idempotency test passed!")
            else:
                print("✗ Idempotency test failed - duplicate items created")
        
        return True
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        raise
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(test_load_items())

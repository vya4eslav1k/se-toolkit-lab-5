"""Test script to verify load_logs() implementation."""

import asyncio
import sys
from pathlib import Path

# Add the src directory to the Python path
src_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(src_dir))

from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import SQLModel, create_engine, select
from sqlalchemy.ext.asyncio import create_async_engine

from app.etl import fetch_items, fetch_logs, load_items, load_logs
from app.settings import settings
from app.models.interaction import InteractionLog
from app.models.learner import Learner


async def test_load_logs():
    """Test loading logs into the database."""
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
            # Fetch items and logs from API
            print("\n--- Fetching items from API ---")
            items = await fetch_items()
            print(f"✓ Fetched {len(items)} items")
            
            print("\n--- Fetching logs from API (first 100 for testing) ---")
            all_logs = await fetch_logs()
            # Test with a smaller batch first
            logs = all_logs[:100]
            print(f"✓ Testing with {len(logs)} logs")
            
            # Load items first (required for load_logs)
            print("\n--- Loading items into database ---")
            new_items = await load_items(items, session)
            print(f"✓ Created {new_items} new items")
            
            # Count existing records before load
            existing_learners = await session.exec(select(Learner))
            learners_before = len(existing_learners.all())
            existing_interactions = await session.exec(select(InteractionLog))
            interactions_before = len(existing_interactions.all())
            print(f"Learners before load: {learners_before}")
            print(f"Interactions before load: {interactions_before}")
            
            # Load logs into database
            print("\n--- Loading logs into database ---")
            new_count = await load_logs(logs, items, session)
            print(f"✓ Created {new_count} new interactions")
            
            # Count records after load
            all_learners = await session.exec(select(Learner))
            learners_after = len(all_learners.all())
            all_interactions = await session.exec(select(InteractionLog))
            interactions_after = len(all_interactions.all())
            print(f"Learners after load: {learners_after}")
            print(f"Interactions after load: {interactions_after}")
            
            # Show sample interactions
            print("\nSample interactions in database:")
            sample = all_interactions.all()[:3]
            for interaction in sample:
                print(f"  - external_id={interaction.external_id}, learner_id={interaction.learner_id}, item_id={interaction.item_id}, score={interaction.score}")
            
            # Test idempotency - run load again
            print("\n--- Testing idempotency (loading again) ---")
            new_count_2 = await load_logs(logs, items, session)
            print(f"✓ Created {new_count_2} new interactions (should be 0)")
            
            if new_count_2 == 0:
                print("✓ Idempotency test passed!")
            else:
                print("✗ Idempotency test failed - duplicate interactions created")
        
        return True
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        raise
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(test_load_logs())

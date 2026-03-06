"""Test script to verify fetch_items() implementation."""

import asyncio
import sys
from pathlib import Path

# Add the src directory to the Python path
src_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(src_dir))

from app.etl import fetch_items
from app.settings import settings


async def test_fetch_items():
    """Test fetching items from the autochecker API."""
    print(f"Fetching items from: {settings.autochecker_api_url}")
    print(f"Using email: {settings.autochecker_email}")
    
    try:
        items = await fetch_items()
        print(f"\n✓ Successfully fetched {len(items)} items")
        
        # Show first few items as sample
        if items:
            print("\nSample items:")
            for item in items[:5]:
                print(f"  - {item}")
        
        return items
    except Exception as e:
        print(f"\n✗ Error: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(test_fetch_items())

"""Test script to verify fetch_logs() implementation."""

import asyncio
import sys
from datetime import datetime
from pathlib import Path

# Add the src directory to the Python path
src_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(src_dir))

from app.etl import fetch_logs
from app.settings import settings


async def test_fetch_logs():
    """Test fetching logs from the autochecker API."""
    print(f"Fetching logs from: {settings.autochecker_api_url}")
    print(f"Using email: {settings.autochecker_email}")
    
    try:
        # Test without since parameter (fetch all)
        print("\n--- Fetching all logs ---")
        logs = await fetch_logs()
        print(f"✓ Successfully fetched {len(logs)} logs")
        
        # Show first few logs as sample
        if logs:
            print("\nSample logs:")
            for log in logs[:3]:
                print(f"  - {log}")
        
        # Test with since parameter (incremental sync)
        if logs:
            print("\n--- Testing incremental sync ---")
            # Use the timestamp of the last log as "since" (convert to datetime)
            since_ts = datetime.fromisoformat(logs[-1]["submitted_at"])
            print(f"Fetching logs since: {since_ts}")
            new_logs = await fetch_logs(since=since_ts)
            print(f"✓ Fetched {len(new_logs)} additional logs")
        
        return logs
    except Exception as e:
        print(f"\n✗ Error: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(test_fetch_logs())

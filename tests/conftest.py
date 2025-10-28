"""
Pytest configuration and fixtures
"""
import pytest
import asyncio
import sys
import os

# Add project root (one level up from /tests)
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(autouse=True)
async def cleanup_storage():
    """Cleanup storage between tests"""
    yield
    # Could add cleanup logic here if needed
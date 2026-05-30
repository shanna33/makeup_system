import os
import logging
from typing import AsyncGenerator
import asyncpg
from dotenv import load_dotenv

# Load environment variables from .env file (if present)
load_dotenv()

# Setup logger
logger = logging.getLogger("inventory_api.database")
logging.basicConfig(level=logging.INFO)

# Fetch database configuration from environment variables
DATABASE_URL = os.environ.get(
    "DATABASE_URL", 
    "postgresql://postgres:postgres@localhost:5432/inventory_db"
)

class DatabaseManager:
    def __init__(self):
        self.pool: asyncpg.Pool | None = None

    async def connect(self):
        """Initializes the database connection pool."""
        if self.pool is not None:
            logger.warning("Database connection pool is already initialized.")
            return

        try:
            logger.info("Initializing asyncpg connection pool...")
            self.pool = await asyncpg.create_pool(
                dsn=DATABASE_URL,
                min_size=2,
                max_size=10,
                max_inactive_connection_lifetime=300.0,
                timeout=30.0
            )
            logger.info("Database connection pool initialized successfully.")
        except Exception as e:
            logger.error(f"Failed to initialize database connection pool: {e}")
            raise e

    async def disconnect(self):
        """Closes the connection pool gracefully."""
        if self.pool is None:
            logger.warning("No active database connection pool to disconnect.")
            return

        try:
            logger.info("Closing database connection pool...")
            await self.pool.close()
            self.pool = None
            logger.info("Database connection pool closed successfully.")
        except Exception as e:
            logger.error(f"Error while closing database connection pool: {e}")

    async def get_connection(self) -> AsyncGenerator[asyncpg.Connection, None]:
        """
        Dependency injection helper to yield a database connection from the pool.
        Ensures that connections are returned back to the pool automatically.
        """
        if self.pool is None:
            raise RuntimeError("Database pool has not been initialized. Call connect() first.")

        async with self.pool.acquire() as connection:
            yield connection

    async def check_health(self) -> bool:
        """Runs a simple check query to test connectivity."""
        if self.pool is None:
            return False
        try:
            async with self.pool.acquire() as conn:
                await conn.fetchval("SELECT 1")
            return True
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False

# Global database manager instance
db_manager = DatabaseManager()

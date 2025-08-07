from typing import Optional, AsyncGenerator, List
import asyncpg


class DBService:
    def __init__(self, dsn: str):
        self._dsn = dsn
        self._pool: Optional[asyncpg.pool.Pool] = None

    async def connect(self):
        self._pool = await asyncpg.create_pool(dsn=self._dsn, min_size=1, max_size=10)

    async def disconnect(self):
        if self._pool:
            await self._pool.close()

    async def _execute(self, query: str, *args):
        async with self._pool.acquire() as conn:
            return await conn.execute(query, *args)

    async def select(self, query: str, *args):
        async with self._pool.acquire() as conn:
            return await conn.fetchrow(query, *args)

    async def select_all(self, query: str, *args):
        async with self._pool.acquire() as conn:
            return await conn.fetch(query, *args)

    async def insert(self, query: str, *args):
        async with self._pool.acquire() as conn:
            return await conn.fetchrow(query, *args)

    async def update(self, query: str, *args):
        async with self._pool.acquire() as conn:
            return await conn.fetchrow(query, *args)

    async def delete(self, query: str, *args):
        return await self._execute(query, *args)
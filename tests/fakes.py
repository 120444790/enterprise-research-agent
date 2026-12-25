from contextlib import asynccontextmanager
from types import SimpleNamespace

class FakeConnection:

    async def execute(self, statement):
        return 1

class FakeEngine:

    @asynccontextmanager
    async def connect(self):
        yield FakeConnection()

    async def dispose(self):
        pass

class FakeSessionFactory:

    def __call__(self):
        raise NotImplementedError

class FakeRedis:

    def __init__(self, available=True):
        self.available = available
        self.closed = False

    async def ping(self):
        if not self.available:
            raise ConnectionError("Redis unavailable")

        return True

    async def aclose(self):
        self.closed = True

class FakeDatabase:

    def __init__(self):
        self.engine = FakeEngine()
        self.session_factory = FakeSessionFactory()
        self.disposed = False

    async def dispose(self):
        self.disposed = True

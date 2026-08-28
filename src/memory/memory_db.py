from typing import Any
from sqlalchemy import delete
from .sqldb import ResponseMemory
from .database import engine, Base, startup
from sqlalchemy.ext.asyncio import AsyncSession



class MemoryDB:
    def __init__(self, session:AsyncSession):
        self.session = session
        self.temp_memory_access = []

    async def Save_Memory(self, message:dict[str,Any]):
        await startup()

        memory = ResponseMemory(user_message=message.get("user_message"), 
                                ai_message=message.get("ai_message"),
                                )

        self.session.add(memory)

        await self.session.commit()
        await self.session.refresh(memory)

        return memory

    async def Delete_Memory(self):
        # Wrap the block in an active transaction context
        async with self.session.begin_nested():  # Or use self.session.begin() if it's a root session
            await self.session.execute(
                delete(ResponseMemory),
                execution_options={"synchronize_session": "fetch"}
            )
        # The nested block flushes changes natively, but call commit to finalize disk write
        await self.session.commit()

    def memory_checkpoint(self, message:dict[str, Any]):
        self.temp_memory_access.append({
            "user_message" : message.get("user_message"),
            "ai_message" : message.get("ai_message"),
        })

        return self.temp_memory_access

    def Show_memory():
        pass
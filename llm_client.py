from openai import AsyncOpenAI
from dotenv import load_dotenv


class LLMClient:
    def __init__(self) -> None:
        self._client: AsyncOpenAI | None = None

    def get_client(self) -> AsyncOpenAI:
        if self._client is None:
            pass
    
    async def close(self) -> None:
        if self._client:
            await self._client.close()
            self._client = None
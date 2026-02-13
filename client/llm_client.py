from typing import Any, AsyncGenerator
from openai import AsyncOpenAI
from dotenv import load_dotenv
from client.Config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL
from client.response import EventType, StreamEvent, TextDelta, TokenUsage

load_dotenv()


class LLMClient:
    """this class responsible for creating the connection with a client"""

    def __init__(self) -> None:
        self._client: AsyncOpenAI | None = None



    def get_client(self) -> AsyncOpenAI:

        if self._client is None:
            self._client = AsyncOpenAI(
                api_key=OPENROUTER_API_KEY, base_url=OPENROUTER_BASE_URL
            )
        return self._client



    async def close(self) -> None:
        if self._client:
            await self._client.close()
            self._client = None


    async def chat_completion(
        self,
        messages: list[dict[str, Any]],
        stream: bool = True,
    ) -> AsyncGenerator[StreamEvent,None]:
        

        client = self.get_client()

        # this is the kwargs to pass for the stream and non stream response funcitons
        kwargs = {
            "model": "openai/gpt-oss-120b:free",
            "messages": messages,
            "stream": stream,
            "extra_body": {
                    "include_reasoning": False, 
            },
        }

        if stream:
            async for event in self._stream_response(client,kwargs):
                yield event
        else:
            event = await self._non_stream_response(client, kwargs)
            yield event
        return




    async def _stream_response(
        self,
        client: AsyncOpenAI,
        kwargs: dict[str, Any],
    ) -> AsyncGenerator[StreamEvent,None]:
        
        response = await client.chat.completions.create(**kwargs)

        usage: TokenUsage | None = None
        finish_reason:str |None = None

        async for chunk in response:
            if hasattr(chunk,'usage') and chunk.usage:
                usage = TokenUsage(
                prompt_tokens=response.usage.prompt_tokens,
                completion_tokens=response.usage.completion_tokens,
                total_tokens=response.usage.completion_tokens,
                cached_tokens=response.usage.prompt_tokens_details.cached_tokens,
            )
            
            if not chunk.choices:
                continue

            choice = chunk.choices[0]
            delta = choice.delta

            if choice.finish_reason:
                finish_reason = choice.finish_reason
            
            if delta.content:
                yield StreamEvent(type=EventType.TEXT_DELTA,
                                  text_delta=TextDelta(delta.content))
            



                

        # choice = response.choices[0]
        # message = choice.messages

        # text_delta = None
        # if message.content:
        #     text_delta = TextDelta(content=message.content)

        # usage = None
        # if response.TokenUsage(
        #     response
        # )




    async def _non_stream_response(
        self,
        client: AsyncOpenAI,
        kwargs: dict[str, Any],
    ) -> StreamEvent:
        

        response = await client.chat.completions.create(**kwargs)
        choice = response.choices[0]
        message = choice.message
        text_delta = None
        if message.content:
            text_delta = TextDelta(content=message.content)

        usage = None

        if response.usage:
            usage = TokenUsage(
                prompt_tokens=response.usage.prompt_tokens,
                completion_tokens=response.usage.completion_tokens,
                total_tokens=response.usage.completion_tokens,
                cached_tokens=response.usage.prompt_tokens_details.cached_tokens,
            )

        return StreamEvent(
            type = EventType.MESSAGE_COMPLETE,
            text_delta= text_delta,
            finish_reason=choice.finish_reason,
            usage=usage

        )

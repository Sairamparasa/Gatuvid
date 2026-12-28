#starting point of the project mini chatgpt

from __future__ import annotations
from collections.abc import Iterator

SYSTEM = " you are a helpful assistant for creating Gatuvid -( Find the way. Then go) employees . be concise"

def to_messages(history : list[dict])->list[dict]:
    return [{'role':'system','content':SYSTEM} , *history]

def reply(agent, message: str, thread_id: str) -> str:
    result = agent.invoke(
        {"messages": [{"role": "user", "content": message}]},
        config={
            "configurable": {"thread_id": thread_id},
            "recursion_limit": 50,
        },
    )

    return result["messages"][-1].text


def stream_reply(model,history:list[dict])->Iterator[str]:

    for chunk in model.stream(to_messages(history)):
        if chunk.content:
            yield chunk.content
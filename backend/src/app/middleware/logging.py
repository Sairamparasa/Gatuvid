import logging
from time import perf_counter
from langchain.agents.middleware import wrap_model_call
from langchain.messages import AIMessage

from langchain.agents.middleware import wrap_tool_call

logger = logging.getLogger(__name__)

@wrap_model_call
def log_model_call(request, handler):
    start = perf_counter()
    usage = {}
    status = "error"

    try:
        response = handler(request)

        for message in response.result:
            if isinstance(message, AIMessage):
                usage = message.usage_metadata or {}

        status = "success"
        return response
    finally:
        logger.info(
            "model=%s status=%s input_tokens=%s "
            "output_tokens=%s duration_ms=%.2f",
            type(request.model).__name__,
            status,
            usage.get("input_tokens"),
            usage.get("output_tokens"),
            (perf_counter() - start) * 1000,
        )
@wrap_tool_call
def log_tool_call(request, handler):
    name = request.tool_call["name"]
    start = perf_counter()
    status = "error"

    try:
        result = handler(request)
        status = getattr(result, "status", "success")
        return result
    finally:
        logger.info(
            "tool=%s status=%s duration_ms=%.2f",
            name,
            status,
            (perf_counter() - start) * 1000,
        )
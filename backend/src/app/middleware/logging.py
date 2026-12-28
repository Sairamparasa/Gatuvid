import logging
from time import perf_counter

from langchain.agents.middleware import wrap_tool_call

logger = logging.getLogger(__name__)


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
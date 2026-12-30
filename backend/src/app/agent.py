from langchain.agents.middleware import ModelCallLimitMiddleware
from langchain.agents import create_agent
from .tools.web_search import web_search
from .models import get_model
from .tools.datetime_tool import get_datetime
from .middleware.logging import log_tool_call
from langchain.agents.middleware import ToolCallLimitMiddleware
from langchain.agents.middleware import ModelRetryMiddleware
from langchain.agents.middleware import ToolRetryMiddleware
from tavily import TimeoutError as TavilyTimeoutError
from langchain.agents.middleware import ToolErrorMiddleware
from .middleware.errors import tool_error_message
import logging
from .tools.knowledge_search import knowledge_search
from .prompts import GENERAL_SYSTEM_PROMPT

def get_agent(checkpointer):
    return create_agent(
        model=get_model(),
        checkpointer=checkpointer,
        middleware=[log_tool_call,
            ModelCallLimitMiddleware(
                run_limit=5,
                exit_behavior="end",),
            ToolCallLimitMiddleware(run_limit=3),
            ModelRetryMiddleware(
                    max_retries=2,
                    initial_delay=1.0,
                    backoff_factor=2.0,
                    ),
            ToolErrorMiddleware(tool_error_message),
            ToolRetryMiddleware(
                    tools=["web_search"],
                    max_retries=2,
                    retry_on=(TavilyTimeoutError,),
                    on_failure="error",
                ),
          
                    ],
    
        tools=[get_datetime, web_search],
            system_prompt=GENERAL_SYSTEM_PROMPT,
            )


logging.basicConfig(level=logging.INFO)
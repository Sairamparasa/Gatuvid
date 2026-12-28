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

def get_agent():
    return create_agent(
        model=get_model(),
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
            
            ToolRetryMiddleware(
                tools=["web_search"],
                max_retries=2,
                initial_delay=1.0,
                retry_on=(TavilyTimeoutError,),
                on_failure="error",
            ),    
                    ],
    
        tools=[get_datetime,web_search],
        system_prompt="u are a specialized assistant , and remember the thing that ur cutoff date is not present time , so if user asks something , use the tools to answer instead of answering generally",
    )


logging.basicConfig(level=logging.INFO)
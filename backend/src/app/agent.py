from langchain.agents import create_agent
from .tools.web_search import web_search
from .models import get_model
from .tools.datetime_tool import get_datetime


def get_agent():
    return create_agent(
        model=get_model(),
        tools=[get_datetime,web_search],
        system_prompt="You are Gatuvid, a helpful and concise assistant.everytime user asks something , refer the datetimetool , its must , understanf the current date and act accordingly",
    )
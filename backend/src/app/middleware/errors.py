def tool_error_message(exc, request) -> str:
    name = request.tool_call["name"]
    return f"{name} failed. Inform the user that this operation was unsuccessful."

from typing import Callable, TypeVar

F = TypeVar('F', bound=Callable[..., object])

def function_tool(func: F) -> F:
    """Simple decorator used for tests."""
    return func

from typing import override
from semantic_kernel.functions import kernel_function
from .plugin_base import IPlugin

class TimePlugin(IPlugin):
    
    @override
    def get_name(self) -> str:
        return "TimePlugin"

    @kernel_function(description="Get the current time in ISO 8601 format.")
    def get_current_time(self) -> str:
        from datetime import datetime
        return datetime.utcnow().isoformat() + "Z"

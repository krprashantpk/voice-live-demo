from abc import ABC, abstractmethod

class IPlugin(ABC):
    @abstractmethod
    def get_name(self) -> str:
        """Return the name of the plugin."""
        pass

from abc import ABC, abstractmethod
import pandas as pd
from core.events import Signal

class Strategy(ABC):
    name: str

    @abstractmethod
    def on_history(self, df: pd.DataFrame) -> None: ...
    @abstractmethod
    def on_bar(self, df: pd.DataFrame) -> list[Signal]: ...
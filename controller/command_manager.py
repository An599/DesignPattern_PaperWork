from abc import ABC, abstractmethod
from typing import List


class Command(ABC):
    
    @abstractmethod
    def execute(self) -> None:
        pass
    
    @abstractmethod
    def undo(self) -> None:
        pass
    
    @abstractmethod
    def get_description(self) -> str:
        pass


class CommandManager:
    
    def __init__(self, max_history: int = 50):
        self._history: List[Command] = []
        self._redo_stack: List[Command] = []
        self._max_history = max_history
    
    def execute(self, command: Command) -> None:
        command.execute()
        self._history.append(command)
        
        self._redo_stack.clear()
        
        if len(self._history) > self._max_history:
            self._history.pop(0)
    
    def undo(self) -> bool:
        if not self.can_undo():
            return False
        
        command = self._history.pop()
        command.undo()
        self._redo_stack.append(command)
        return True
    
    def redo(self) -> bool:
        if not self.can_redo():
            return False
        
        command = self._redo_stack.pop()
        command.execute()
        self._history.append(command)
        return True
    
    def can_undo(self) -> bool:
        return len(self._history) > 0
    
    def can_redo(self) -> bool:
        return len(self._redo_stack) > 0
    
    def get_history(self) -> List[str]:
        return [cmd.get_description() for cmd in self._history]
    
    def clear_history(self) -> None:
        self._history.clear()
        self._redo_stack.clear()
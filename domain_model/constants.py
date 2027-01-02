from enum import Enum


class SessionState(str, Enum):
    NEW = "NEW"
    RUNNING = "RUNNING"
    FINISHED = "FINISHED"

    def __str__(self) -> str:
        return str.__str__(self)
    
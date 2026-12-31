from typing import Protocol


class DatabaseSession(Protocol):
    def commit(self):
        ...
from typing import Protocol


class CommitableSession(Protocol):
    def commit(self):
        ...
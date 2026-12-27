
from typing import Protocol

class Shuffler(Protocol):
    def __call__(self, n: int, seed: int) -> list [int]:
        ...
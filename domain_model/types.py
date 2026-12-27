
from __future__ import annotations

from typing import TYPE_CHECKING, Optional, Protocol, runtime_checkable

if TYPE_CHECKING:
    from domain_model.model import Matcher, User

class Shuffler(Protocol):
    def __call__(self, n: int, seed: int) -> list [int]:
        ...


@runtime_checkable
class Session(Protocol):
    @property
    def session_id(self) -> str:
        ...

    @property
    def owner(self) -> User:
        ...

    @property
    def participants(self) -> set[User] | frozenset[User]:
        ...

    @property
    def matcher(self) -> Optional[Matcher]:
        ...

    @property
    def assignments(self) -> Optional[dict[User, User]]:
        ...

    def add_participant(self, user: User) -> Session:
        ...

    def remove_participant(self, user: User) -> Session:
        ...
        
    def start(self, matcher: Matcher) -> Session:
        ...

    def finish(self) -> Session:
        ...

    def __contains__(self, item: object) -> bool:
        ...

    def __eq__(self, value: object) -> bool:
        ...

    def __hash__(self) -> int:
        ...
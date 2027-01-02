
from __future__ import annotations

from typing import TYPE_CHECKING, Iterator, Optional, Protocol, runtime_checkable

from domain_model.constants import SessionState

if TYPE_CHECKING:
    from domain_model.model import Matcher, User


@runtime_checkable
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
    def seed(self) -> Optional[int]:
        ...

    @property
    def state(self) -> SessionState:
        ...

    @property
    def assignments(self) -> Optional[dict[User, User]]:
        ...

    def add_participant(self, user: User) -> Session:
        ...

    def remove_participant(self, user: User) -> Session:
        ...
        
    def start(self, matcher: Matcher, seed: int) -> Session:
        ...

    def finish(self) -> Session:
        ...

    def __contains__(self, item: object) -> bool:
        ...

    def __eq__(self, other: object) -> bool:
        ...

    def __hash__(self) -> int:
        ...

    def __iter__(self) -> Iterator[User]:
        ...
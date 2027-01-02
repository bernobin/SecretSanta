from abc import ABC
from dataclasses import dataclass, field
from typing import Self

from domain_model.constants import SessionState
from domain_model.exceptions import CannotModifyParticipants, InvalidSessionStateTransition, InvalidShufflerFunction
from domain_model.types import Session, Shuffler
    

@dataclass(frozen=True)
class User:
    user_id: int
    username: str

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, User):
            return False
        return self.user_id == other.user_id

    def __gt__(self, other: object) -> bool:
        if not isinstance(other, User):
            raise TypeError(f"'>' not supported between instances of {self.__class__} and {other.__class__}")
        return self.user_id > other.user_id

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, User):
            raise TypeError(f"'>' not supported between instances of {self.__class__} and {other.__class__}")
        return self.user_id < other.user_id

    def __hash__(self) -> int:
        return hash(self.user_id)


class ShufflerRegistry():
    _shufflers: dict[str, Shuffler]

    def __init__(self, shufflers: dict[str, Shuffler] = {}) -> None:
        self._shufflers = shufflers
        pass

    def register(self, identifier: str, algorithm: Shuffler) -> None:
        self._shufflers[identifier] = algorithm

    def get(self, identifier: str) -> Shuffler:
        if identifier in self._shufflers:
            return self._shufflers[identifier]

        raise InvalidShufflerFunction(f"No information is stored about shuffler {identifier}.")
        


@dataclass(frozen=True)
class Matcher:
    identifier: str
    registry: ShufflerRegistry

    @property
    def algorithm(self) -> Shuffler:
        return self.registry.get(identifier=self.identifier)

    def validate(self, participants: list[User], seed: int) -> None:
        n = len(participants)
        
        shuffles = [self.algorithm(n, seed) for _ in range(5)]
        shuffle = shuffles[0]

        if any(shuffle != s for s in shuffles[1:]):
            raise InvalidShufflerFunction("The shuffler function must produce a consistent shuffle for the same input.")

        shuffle = shuffles[0]
        if set(shuffle) != set(range(n)):
            raise InvalidShufflerFunction(f'The shuffler function must be a map: ({n}) -> {{0, ..., {n - 1}}}.')

        if any(i == shuffle[i] for i in range(n)):
            raise InvalidShufflerFunction("The shuffler function must produce a valid shuffle where no participant is assigned to themselves.")

    def shuffle(self, participants: list[User], seed: int) -> dict[User, User]:
        shuffled_indices = self.algorithm(len(participants), seed)

        return {
            participants[i]: participants[shuffled_indices[i]]
            for i in range(len(participants))
        }


@dataclass(frozen=True, kw_only=True)
class SessionBase(ABC):
    session_id: str
    owner: User
    participants: set[User] | frozenset[User] = field(default_factory=lambda: frozenset[User]())

    @property
    def state(self) -> SessionState:
        ...

    def __post_init__(self):
        object.__setattr__(
            self,
            "participants",
            frozenset(self.participants | {self.owner})
        )

    def __contains__(self, item: object) -> bool:
        if not isinstance(item, User):
            return False
        
        return item in self.participants

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Session):
            return False

        return self.session_id == other.session_id and self.owner == other.owner and self.participants == other.participants
    

    def __hash__(self) -> int:
        return hash(self.session_id)

    def __iter__(self):
        return iter(sorted(self.participants))


@dataclass(frozen=True, eq=False)
class SessionNew(SessionBase):
    @property
    def matcher(self) -> None:
        return None

    @property
    def seed(self) -> None:
        return None

    @property
    def assignments(self) -> None:
        return None

    @property
    def state(self) -> SessionState:
        return SessionState.NEW

    def add_participant(self, user: User) -> Session:
        return SessionNew(
            session_id=self.session_id,
            owner=self.owner,
            participants=self.participants.difference({user}).union({user})
        )

    def remove_participant(self, user: User) -> Session:
        if user == self.owner:
            raise CannotModifyParticipants(f"Cannot remove the owner of a session.")
        
        return SessionNew(
            session_id=self.session_id,
            owner=self.owner,
            participants = self.participants.difference({user})
        )
    
    def start(self, matcher: Matcher, seed: int) -> Session:
        return SessionRunning(
            session_id=self.session_id,
            owner=self.owner,
            matcher=matcher,
            seed=seed,
            participants=self.participants
        )

    def finish(self) -> Self:
        raise InvalidSessionStateTransition("The session has not yet been started.")


@dataclass(frozen=True, eq=False)
class SessionRunning(SessionBase):
    matcher: Matcher
    seed: int

    def __post_init__(self):
        super().__post_init__()

        try:
            self.matcher.validate(
                participants=list(self.participants),
                seed=self.seed
            )
        except InvalidShufflerFunction as e:
            raise InvalidSessionStateTransition('Provided shuffle function is invalid.') from e

        if (len(self.participants) < 2):
            raise InvalidSessionStateTransition('A running Session requires at least 2 participants.')

        
    @property
    def assignments(self) -> dict[User, User]:
        return self.matcher.shuffle(
            participants=list(self.participants),
            seed=self.seed
        )

    @property
    def state(self) -> SessionState:
        return SessionState.RUNNING

    def start(self, matcher: Matcher, seed: int) -> Session:
        raise InvalidSessionStateTransition("The session has already started")

    def finish(self) -> Session:
        return SessionFinished(
            session_id=self.session_id,
            owner=self.owner,
            matcher=self.matcher,
            seed=self.seed,
            participants=self.participants
        )

    def add_participant(self, user: User) -> Session:
        raise CannotModifyParticipants("Cannot add participants to a session that is in progress.")

    def remove_participant(self, user: User) -> Session:
        raise CannotModifyParticipants("Cannot remove participants from a session that is in progress.")


@dataclass(frozen=True, eq=False)
class SessionFinished(SessionBase):
    matcher: Matcher
    seed: int

    def __post_init__(self):
        super().__post_init__()

        try:
            self.matcher.validate(
                participants=list(self.participants),
                seed=self.seed
            )
        except InvalidShufflerFunction as e:
            raise InvalidSessionStateTransition('Provided shuffle function is invalid.') from e

        if (len(self.participants) < 2):
            raise InvalidSessionStateTransition('A running Session requires at least 2 participants.')

        
    @property
    def assignments(self) -> dict[User, User]:
        return self.matcher.shuffle(
            participants=list(self.participants),
            seed=self.seed
        )

    @property
    def state(self) -> SessionState:
        return SessionState.FINISHED

    def start(self, matcher: Matcher, seed: int) -> Session:
        raise InvalidSessionStateTransition("The session has already finished")

    def finish(self) -> Session:
        raise InvalidSessionStateTransition("The session has already finished")

    def add_participant(self, user: User) -> Session:
        raise CannotModifyParticipants("Cannot add participants to a session that is finished.")

    def remove_participant(self, user: User) -> Session:
        raise CannotModifyParticipants("Cannot remove participants from a session that is finished.")

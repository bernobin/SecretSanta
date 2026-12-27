from dataclasses import dataclass, field
from itertools import combinations
from typing import Optional, Self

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


@dataclass(frozen=True)
class Matcher:
    seed: int
    algorithm: Shuffler

    def validate(self, n: int) -> None:
        shuffles = [self.algorithm(n, self.seed) for _ in range(5)]

        if any(shuffle1 != shuffle2 for (shuffle1, shuffle2) in combinations(shuffles, 2)):
            raise InvalidShufflerFunction("The shuffler function must produce a consistent shuffle for the same input.")

        shuffle = shuffles[0]
        if set(shuffle) != set(range(n)):
            raise InvalidShufflerFunction(f'The shuffler function must be a map: ({n}) -> {{0, ..., {n - 1}}}.')

        if any(i == shuffle[i] for i in range(n)):
            raise InvalidShufflerFunction("The shuffler function must produce a valid shuffle where no participant is assigned to themselves.")

    def shuffle(self, n: int) -> list[int]:
        return self.algorithm(n=n, seed=self.seed)


@dataclass(frozen=True)
class SessionNew:
    session_id: str
    owner: User
    matcher: None = None
    participants: set[User] | frozenset[User] = field(default_factory=lambda: frozenset[User]())

    def __post_init__(self):
        object.__setattr__(
            self,
            "participants",
            frozenset(self.participants.union({self.owner}))
        )

    @property
    def assignments(self) -> None:
        return None

    def add_participant(self, user: User) -> Session:
        return SessionNew(
            session_id=self.session_id,
            owner=self.owner,
            participants=self.participants.difference({user}).union({user})
        )

    def remove_participant(self, user: User) -> Session:
        return SessionNew(
            session_id=self.session_id,
            owner=self.owner,
            participants = self.participants.difference({user})
        )
    
    def start(self, matcher: Matcher) -> Session:
        return SessionRunning(
            session_id=self.session_id,
            owner=self.owner,
            matcher=matcher,
            participants=self.participants
        )

    def finish(self) -> Self:
        raise InvalidSessionStateTransition("Can only finish a session that is in the IN_PROGRESS state.")

    def __contains__(self, item: object) -> bool:
        if not isinstance(item, User):
            return False
        
        return item in self.participants

    def __eq__(self, value: object) -> bool:
        if not isinstance(value, Session):
            return False

        return self.session_id == value.session_id

    def __hash__(self) -> int:
        return hash(self.session_id)



@dataclass(frozen=True)
class SessionRunning:
    session_id: str
    owner: User
    matcher: Matcher
    participants: set[User] | frozenset[User] = field(default_factory=lambda: frozenset[User]())

    def __post_init__(self):
        object.__setattr__(
            self,
            "participants",
            frozenset(self.participants.union({self.owner}))
        )

        try:
            self.matcher.validate(len(self.participants))
        except InvalidShufflerFunction as e:
            raise InvalidSessionStateTransition('Provided shuffle function is invalid.') from e

        if (len(self.participants) < 2):
            raise InvalidSessionStateTransition('A running Session requires at least 2 participants.')

        
    @property
    def assignments(self) -> Optional[dict[User, User]]:
        enumerated_participants = sorted(self.participants)
        shuffled_indices = self.matcher.shuffle(len(enumerated_participants))

        return {
            enumerated_participants[i]: enumerated_participants[shuffled_indices[i]]
            for i in range(len(enumerated_participants))
        }

    def start(self, matcher: Matcher) -> Session:    
        raise InvalidSessionStateTransition("The session has already started")

    def finish(self) -> Session:
        return SessionFinished(
            session_id=self.session_id,
            owner=self.owner,
            matcher=self.matcher,
            participants=self.participants
        )

    def add_participant(self, user: User) -> Session:
        raise CannotModifyParticipants("Cannot add participants to a session that is in progress.")

    def remove_participant(self, user: User) -> Session:
        raise CannotModifyParticipants("Cannot remove participants from a session that is in progress.")

    def __contains__(self, item: object) -> bool:
        if not isinstance(item, User):
            return False
        
        return item in self.participants

    def __eq__(self, value: object) -> bool:
        if not isinstance(value, Session):
            return False

        return self.session_id == value.session_id

    def __hash__(self) -> int:
        return hash(self.session_id)



@dataclass(frozen=True)
class SessionFinished:
    session_id: str
    owner: User
    matcher: Matcher
    participants: set[User] | frozenset[User] = field(default_factory=lambda: frozenset[User]())

    def __post_init__(self):
        object.__setattr__(
            self,
            "participants",
            frozenset(self.participants.union({self.owner}))
        )

        try:
            self.matcher.validate(len(self.participants))
        except InvalidShufflerFunction as e:
            raise InvalidSessionStateTransition('Provided shuffle function is invalid.') from e

        if (len(self.participants) < 2):
            raise InvalidSessionStateTransition('A running Session requires at least 2 participants.')

        
    @property
    def assignments(self) -> Optional[dict[User, User]]:
        enumerated_participants = sorted(self.participants)
        shuffled_indices = self.matcher.shuffle(len(enumerated_participants))

        return {
            enumerated_participants[i]: enumerated_participants[shuffled_indices[i]]
            for i in range(len(enumerated_participants))
        }

    def start(self, matcher: Matcher) -> Session:
        raise InvalidSessionStateTransition("The session has already finished")

    def finish(self) -> Session:
        raise InvalidSessionStateTransition("The session has already finished")

    def add_participant(self, user: User) -> Session:
        raise CannotModifyParticipants("Cannot add participants to a session that is finished.")

    def remove_participant(self, user: User) -> Session:
        raise CannotModifyParticipants("Cannot remove participants from a session that is finished.")

    def __contains__(self, item: object) -> bool:
        if not isinstance(item, User):
            return False
        
        return item in self.participants

    def __eq__(self, value: object) -> bool:
        if not isinstance(value, Session):
            return False

        return self.session_id == value.session_id

    def __hash__(self) -> int:
        return hash(self.session_id)

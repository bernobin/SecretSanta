from dataclasses import dataclass, field, replace
from itertools import combinations
from typing import Optional, Self

from domain_model.constants import SESSION_STATE
from domain_model.exceptions import CannotModifyOwner, CannotModifyParticipants, InvalidSessionStateTransition, InvalidShufflerFunction, MissingShufflerFunction, InvalidSessionInitialization
from domain_model.types import Shuffler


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
class Session:
    session_id: str
    owner: User
    state: SESSION_STATE = SESSION_STATE.NEW
    participants: set[User] | frozenset[User] = field(default_factory=lambda: frozenset[User]())
    matcher: Optional[Matcher] = None

    def __post_init__(self):
        object.__setattr__(
            self,
            "participants",
            frozenset(self.participants.union({self.owner}))
        )

        try:
            if (isinstance(self.matcher, Matcher)):
               self.matcher.validate(len(self.participants))
        except InvalidShufflerFunction as e:
            raise InvalidSessionInitialization('Provided shuffle function is invalid') from e
        
    @property
    def assignments(self) -> Optional[dict[User, User]]:
        if self.state == SESSION_STATE.NEW:
            return None
        
        if self.matcher is None:
            raise MissingShufflerFunction("Cannot get assignments without a set shuffler function.")

        enumerated_participants = sorted(self.participants)
        shuffled_indices = self.matcher.shuffle(len(enumerated_participants))

        return {
            enumerated_participants[i]: enumerated_participants[shuffled_indices[i]]
            for i in range(len(enumerated_participants))
        }

    def start_session(self, matcher: Matcher) -> Self:
        if self.state != SESSION_STATE.NEW:
            raise InvalidSessionStateTransition("Can only start a session that is in the NEW state.")

        if len(self.participants) < 2:
            raise InvalidSessionStateTransition("Cannot start a session with fewer than 2 participants.")

        try:
            matcher.validate(len(self.participants))
        except InvalidShufflerFunction as e:
            raise InvalidShufflerFunction("The provided shuffler function is invalid for the current participants.") from e

        return replace(
            self,
            state=SESSION_STATE.IN_PROGRESS,
            matcher=matcher
        )

    def finish_session(self) -> Self:
        if self.state != SESSION_STATE.IN_PROGRESS:
            raise InvalidSessionStateTransition("Can only finish a session that is in the IN_PROGRESS state.")

        return replace(
            self,
            state=SESSION_STATE.FINISHED
        )

    def add_participant(self, user: User) -> Self:
        if self.state != SESSION_STATE.NEW:
            raise CannotModifyParticipants("Cannot add participants to a session that is not in the NEW state.")

        updated_participants = self.participants.difference({user}).union({user})
        return replace(
            self,
            participants=updated_participants
        )

    def remove_participant(self, user: User) -> Self:
        if self.state != SESSION_STATE.NEW:
            raise CannotModifyParticipants("Cannot remove participants from a session that is not in the NEW state.")

        if user == self.owner:
            raise CannotModifyOwner("Cannot remove the owner of the session.")

        return replace(
            self,
            participants = self.participants.difference({user})
        )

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

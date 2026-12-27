from dataclasses import dataclass
from itertools import combinations
from typing import Callable, Optional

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


# @dataclass(frozen=True)
class Session:
    def __init__(
            self, 
            session_id: str, 
            owner: User, 
            state: SESSION_STATE = SESSION_STATE.NEW, 
            participants: Optional[set[User]] = None,
            matcher: Optional[Matcher] = None
        ) -> None:
        self._session_id = session_id
        self._owner = owner
        self._participants: set[User] = {owner}.union(participants or set())
        self._state = state
        self._shuffle: Optional[Callable[[int], list[int]]] = None

        if (not isinstance(matcher, Matcher)):
            return

        try:
            matcher.validate(len(self.participants))
            self._shuffle = matcher.shuffle
        except InvalidShufflerFunction as e:
            raise InvalidSessionInitialization('Provided shuffle function is invalid') from e

    @property
    def session_id(self) -> str:
        return self._session_id

    @property
    def owner(self) -> User:
        return self._owner

    @property
    def participants(self) -> set[User]:
        return self._participants.copy()

    @property
    def state(self) -> SESSION_STATE:
        return self._state

    @property
    def shuffle(self) -> Optional[Callable[[int], list[int]]]:
        return self._shuffle

    @property
    def assignments(self) -> Optional[dict[User, User]]:
        if self._state == SESSION_STATE.NEW:
            return None
        
        if self._shuffle is None:
            raise MissingShufflerFunction("Cannot get assignments without a shuffler function set.")

        enumerated_participants = sorted(self.participants)
        shuffled_indices = self._shuffle(len(enumerated_participants))

        return {
            enumerated_participants[i]: enumerated_participants[shuffled_indices[i]]
            for i in range(len(enumerated_participants))
        }

    def start_session(self, matcher: Matcher) -> None:  
        if self._state != SESSION_STATE.NEW:
            raise InvalidSessionStateTransition("Can only start a session that is in the NEW state.")

        if len(self.participants) < 2:
            raise InvalidSessionStateTransition("Cannot start a session with fewer than 2 participants.")

        try:
            matcher.validate(len(self.participants))
        except InvalidShufflerFunction as e:
            raise InvalidShufflerFunction("The provided shuffler function is invalid for the current participants.") from e
        
        self._state = SESSION_STATE.IN_PROGRESS
        self._shuffle = matcher.shuffle

    def finish_session(self) -> None:
        if self._state != SESSION_STATE.IN_PROGRESS:
            raise InvalidSessionStateTransition("Can only finish a session that is in the IN_PROGRESS state.")
        
        self._state = SESSION_STATE.FINISHED

    def add_participant(self, user: User) -> None:
        if self.state != SESSION_STATE.NEW:
            raise CannotModifyParticipants("Cannot add participants to a session that is not in the NEW state.")

        self._participants.discard(user)
        self._participants.add(user)

    def remove_participant(self, user: User) -> None:
        if self.state != SESSION_STATE.NEW:
            raise CannotModifyParticipants("Cannot remove participants from a session that is not in the NEW state.")

        if user == self._owner:
            raise CannotModifyOwner("Cannot remove the owner of the session.")

        self._participants.discard(user)

    def __contains__(self, item: object) -> bool:
        if not isinstance(item, User):
            return False
        
        return item in self.participants
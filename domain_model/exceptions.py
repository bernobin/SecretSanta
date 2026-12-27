class CannotModifyParticipants(Exception):
    """Raised when trying to edit participants in a session that is not in the NEW state."""

class InvalidSessionStateTransition(Exception):
    """Raised when trying to transition a session to an invalid state."""

class InvalidShufflerFunction(Exception):
    """Raised when the provided shuffler function is invalid for the current session."""
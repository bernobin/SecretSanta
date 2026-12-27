
# Exceptions
class CannotModifyOwner(Exception):
    """Raised when trying to remove the owner of a session."""

class CannotModifyParticipants(Exception):
    """Raised when trying to edit participants in a session that is not in the NEW state."""

class InvalidSessionStateTransition(Exception):
    """Raised when trying to transition a session to an invalid state."""

class MissingShufflerFunction(Exception):
    """Raised when trying to access assignments without a shuffler function set."""

class InvalidShufflerFunction(Exception):
    """Raised when the provided shuffler function is invalid for the current session."""

class InvalidSessionInitialization(Exception):
    """Raised when the initial construction of the Session fails"""
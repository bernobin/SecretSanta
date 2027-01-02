from typing import Optional

from pydantic import BaseModel

from domain_model.constants import SessionState

class SessionData(BaseModel):
    session_id: str
    owner_id: int
    participants: list[int]
    state: SessionState
    algorithm: Optional[str]

class UserData(BaseModel):
    user_id: int
    username: str


class UserGetResponse(UserData):
    pass

class SessionPostRequest(UserData):
    pass

class SessionPostResponse(SessionData):
    pass

class SessionGetRequest(BaseModel):
    pass

class SessionGetResponse(SessionData):
    owner: Optional[UserGetResponse] = None
    pass

class SessionGetAllRequest(BaseModel):
    pass

class SessionGetAllResponse(BaseModel):
    sessions: list[SessionGetResponse]

class SessionPatchRequest(UserData):
    state: Optional[SessionState] = None
    algorithm: Optional[str] = None

class SessionPatchResponse(SessionData):
    pass

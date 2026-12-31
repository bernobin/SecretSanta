from pydantic import BaseModel


class SessionPostRequest(BaseModel):
    user_id: int
    username: str
    session_id: str

class SessionPostResponse(BaseModel):
    session_id: str
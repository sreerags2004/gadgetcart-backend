from pydantic import BaseModel

# Model for the User data
class UserCreate(BaseModel):
    firstName: str
    lastName: str
    email: str
    username: str  # Using 'username' here instead of 'login'
    password: str  # Handling 'password' field directly
    role: str = "buyers"
class LogoutRequest(BaseModel):
    session_id: str
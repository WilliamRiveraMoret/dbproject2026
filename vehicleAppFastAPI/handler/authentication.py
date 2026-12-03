from fastapi import HTTPException
from dao.authentication import AuthDAO, UserCreate, UserLogin

class AuthHandler:
    def signup(self, payload: UserCreate):
        if not payload.username.strip() or not payload.password.strip():
            raise HTTPException(status_code=422, detail="Username and password cannot be empty")
        
        if len(payload.password) < 6:
            raise HTTPException(status_code=400, detail="Password must be at least 6 characters")

        try:
            dao = AuthDAO()
            dao.create_user(payload)
            return {"message": "User created successfully", "username": payload.username}
        except ValueError:
            raise HTTPException(status_code=409, detail="Username already exists")
        except Exception:
            raise HTTPException(status_code=500, detail="Internal server error")
    def login(self, payload: UserLogin):
        if not payload.username.strip() or not payload.password.strip():
            raise HTTPException(status_code=422, detail="Username and password cannot be empty")

        dao = AuthDAO()
        if dao.verify_user(payload):
            return {"message": "Login successful", "username": payload.username}
        else:
            raise HTTPException(status_code=401, detail="Invalid username or password")
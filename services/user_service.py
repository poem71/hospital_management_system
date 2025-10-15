from sqlalchemy.orm import Session
from models.user import User
import hashlib

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

class UserService:
    def __init__(self, db: Session):
        self.db = db

    def create_user(self, username: str, password: str, role: str):
        if self.db.query(User).filter(User.username == username).first():
            raise ValueError("نام کاربری تکراری است!")
        user = User(username=username, password=hash_password(password), role=role)
        self.db.add(user)
        self.db.commit()
        return user

    def authenticate(self, username: str, password: str):
        user = self.db.query(User).filter(User.username == username).first()
        if user and user.password == hash_password(password):
            return user
        return None
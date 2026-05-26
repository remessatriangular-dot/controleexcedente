from datetime import datetime, timedelta
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

# Secret key – in production use env var
SECRET_KEY = "supersecretkeychange_me"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Dummy user store – replace with DB in production
fake_users_db = {
    "admin@example.com": {
        "username": "admin",
        "full_name": "Administrador",
        "email": "admin@example.com",
        "hashed_password": pwd_context.hash("admin123"),
        "disabled": False,
        "role": "admin",
    },
    "auditor@example.com": {
        "username": "auditor",
        "full_name": "Auditor",
        "email": "auditor@example.com",
        "hashed_password": pwd_context.hash("auditor123"),
        "disabled": False,
        "role": "auditor",
    },
    "viewer@example.com": {
        "username": "viewer",
        "full_name": "Visualizador",
        "email": "viewer@example.com",
        "hashed_password": pwd_context.hash("viewer123"),
        "disabled": False,
        "role": "viewer",
    },
}

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_user(email: str) -> Optional[dict]:
    return fake_users_db.get(email)

def authenticate_user(email: str, password: str) -> Optional[dict]:
    user = get_user(email)
    if not user:
        return None
    if not verify_password(password, user["hashed_password"]):
        return None
    return user

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError as e:
        raise Exception("Invalid token") from e

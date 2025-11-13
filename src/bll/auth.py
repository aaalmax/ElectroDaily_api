from passlib.context import CryptContext
import hashlib
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from src.dal.models import UserRole
from src.bll.exceptions import UnauthorizedException, ForbiddenException

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30 * 24 * 60


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except Exception:
        hashed = hashlib.sha256(plain_password.encode()).hexdigest()
        return hashed == hashed_password


def get_password_hash(password: str) -> str:
    try:
        return pwd_context.hash(password[:72])
    except Exception:
        return hashlib.sha256(password.encode()).hexdigest()


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise UnauthorizedException("Token has expired")
    except jwt.JWTClaimsError:
        raise UnauthorizedException("Invalid token claims")
    except JWTError as e:
        raise UnauthorizedException(f"Invalid token: {str(e)}")


class PermissionChecker:
    @staticmethod
    def can_view_all_schedule(user_role: UserRole) -> bool:
        return user_role in [UserRole.ADMINISTRATOR, UserRole.EDITOR, UserRole.MANAGEMENT_STAFF]

    @staticmethod
    def can_modify_schedule(user_role: UserRole) -> bool:
        return user_role in [UserRole.ADMINISTRATOR, UserRole.EDITOR]

    @staticmethod
    def can_view_teacher_schedule(user_role: UserRole) -> bool:
        return user_role in [UserRole.ADMINISTRATOR, UserRole.EDITOR, UserRole.MANAGEMENT_STAFF, UserRole.TEACHER]

    @staticmethod
    def can_view_group_schedule(user_role: UserRole) -> bool:
        return user_role in [UserRole.ADMINISTRATOR, UserRole.EDITOR, UserRole.MANAGEMENT_STAFF, UserRole.TEACHER, UserRole.STUDENT]

    @staticmethod
    def check_permission(user_role: UserRole, permission_func) -> None:
        if not permission_func(user_role):
            raise ForbiddenException("Insufficient permissions")


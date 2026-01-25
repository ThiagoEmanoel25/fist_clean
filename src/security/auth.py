import jwt
import datetime
from typing import Optional, Dict, Any

class AuthService:
    def __init__(self, secret_key: str = "SECRET_KEY_CHANGE_ME", algorithm: str = "HS256"):
        self.secret_key = secret_key
        self.algorithm = algorithm

    def generate_token(self, user_id: str, role: str, valid_minutes: int = 60) -> str:
        """Generates a JWT token."""
        payload = {
            "user_id": user_id,
            "role": role,
            "exp": datetime.datetime.utcnow() + datetime.timedelta(minutes=valid_minutes),
            "iat": datetime.datetime.utcnow()
        }
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)

    def validate_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Validates a JWT token and returns the payload if valid."""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except jwt.ExpiredSignatureError:
            return None # Token expired
        except jwt.InvalidTokenError:
            return None # Invalid token

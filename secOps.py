import os
import bcrypt
import jwt
from dotenv import load_dotenv
from datetime import datetime, timedelta, timezone
from pydantic import BaseModel


load_dotenv()

secret_key = os.getenv("secret_key")
if not secret_key:
    raise RuntimeError("Falta 'secret_key' en las variables de entorno")
ALGORITHM = os.getenv("algorithms", "HS256")
if not ALGORITHM:
    raise RuntimeError("Falta 'algorithms' en las variables de entorno")
            

class PW:
    @staticmethod
    def createPw(pw):
        bits = pw.encode("utf-8")
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(bits, salt)

    @staticmethod
    def checkPw(pwSource, pwTarget):
        bits = pwSource.encode("utf-8")
        if isinstance(pwTarget, str):
            pwTarget = pwTarget.encode("utf-8")
            return bcrypt.checkpw(bits, pwTarget)
        return bcrypt.checkpw(bits,pwTarget)

class TOKEN:
    @staticmethod
    def create(guide):# this metod expect one tuple
        user_name, power = guide
        now = datetime.now(timezone.utc)
        payload = {
            "name": user_name,
            "power": power,
            "iat": now,
            "exp": now + timedelta(minutes=30),
        }
        return jwt.encode(payload, secret_key, algorithm=ALGORITHM)

    @staticmethod
    def decrypt(token):
        return jwt.decode(token, secret_key, algorithms=[ALGORITHM])



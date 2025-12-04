from passlib.context import CryptContext
import random

def generate_otp():
    return str(random.randint(100000, 999999))



pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash(password: str):
    return pwd_context.hash(password)


def verify(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

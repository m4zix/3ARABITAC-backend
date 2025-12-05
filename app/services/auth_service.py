from app.core.security.oauth2 import oauth2_scheme, verify_access_token
from fastapi import Depends, status, HTTPException
from sqlalchemy.orm import Session
from app.models.user import User
import app.db.database as database


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(database.get_db),
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    token_data = verify_access_token(token, credentials_exception)

    user = db.query(User).filter(User.id == token_data.id).first()

    if not user:
        raise credentials_exception

    return user

from fastapi import Depends, status, HTTPException
from app.services.auth_service import get_current_user


def require_role(required_role: str):
    def role_checker(current_user=Depends(get_current_user)):
        if current_user.role.role != required_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not allowed",
            )
        return current_user

    return role_checker

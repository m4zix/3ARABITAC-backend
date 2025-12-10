from typing import List
from fastapi import Response, status, HTTPException, Depends, APIRouter, BackgroundTasks
from app.services.email_service import send_email
from app.models.user import User
from app.models.role import Role
from app.schemas.user import (
    UserCreate,
    UserOut,
    UserUpdate,
    AdminUpdateUser,
    AdminCreateUser,
)
from app.utils import hashing
from app.core.security import roles
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.utils.emails import send_welcome_email

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=UserOut)
def create_user(
    user: UserCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)
):
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    user.password = hashing.hash(user.password)
    new_user = User(**user.dict())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    background_tasks.add_task(
        send_welcome_email,
        to_email=new_user.email,
        user_name=new_user.name,
        send_email=send_email,
    )

    return new_user


@router.post("/admin", status_code=status.HTTP_201_CREATED, response_model=UserOut)
def admin_create_user(
    user: AdminCreateUser,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user=Depends(roles.require_role("admin")),
):
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"User with email '{user.email}' already exists.",
        )

    role = db.query(Role).filter(Role.role == user.role).first()
    if not role:
        raise HTTPException(status_code=400, detail="Role not found")

    new_user = User(**user.dict(exclude={"role"}))
    new_user.role_id = role.id
    new_user.password = hashing.hash(user.password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    background_tasks.add_task(
        send_welcome_email(
            to_email=new_user.email,
            user_name=new_user.name,
            send_email=send_email,
        )
    )

    return new_user


@router.get("/admin", response_model=List[UserOut])
def admin_get_users_data(
    db: Session = Depends(get_db),
    current_user=Depends(roles.require_role("admin")),
):
    return db.query(User).all()


@router.put("/admin/{id}", response_model=UserOut)
def admin_update_user(
    id: int,
    updated_user: AdminUpdateUser,
    db: Session = Depends(get_db),
    current_user=Depends(roles.require_role("admin")),
):
    user_query = db.query(User).filter(User.id == id)
    user = user_query.first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="This user doesn't exist"
        )
    data = updated_user.dict(exclude_unset=True)
    if not data:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="No fields provided to update"
        )
    user_query.update(data, synchronize_session=False)
    db.commit()
    db.refresh(user)
    return user


@router.delete("/admin/{id}", status_code=status.HTTP_204_NO_CONTENT)
def admin_delete_user(
    id: int,
    db: Session = Depends(get_db),
    current_user=Depends(roles.require_role("admin")),
):
    user_query = db.query(User).filter(User.id == id)
    user = user_query.first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="This user doesn't exist",
        )
    user_query.delete(synchronize_session=False)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/profile", response_model=UserOut)
def get_user_data_by_id(
    db: Session = Depends(get_db),
    current_user: int = Depends(roles.get_current_user),
):
    user = db.query(User).filter(User.id == current_user.id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.put("/{id}", response_model=UserOut)
def user_update(
    id: int,
    updated_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(roles.get_current_user),
):
    user_query = db.query(User).filter(User.id == id)
    user = user_query.first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="This user doesn't exist"
        )

    if user.id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not atuthorized to performe requested action",
        )

    data = updated_data.dict(exclude_unset=True)

    if not data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided to update",
        )
    user_query.update(data, synchronize_session=False)
    db.commit()
    return user

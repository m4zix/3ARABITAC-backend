from typing import List
from fastapi import Response, status, HTTPException, Depends, APIRouter
import models
import schemas
import utils
import oauth2
from sqlalchemy.orm import Session
from database import get_db

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.UserOut)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    existing_user = (
        db.query(models.User).filter(models.User.email == user.email).first()
    )
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    user.password = utils.hash(user.password)
    new_user = models.User(**user.dict())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


@router.post(
    "/admin", status_code=status.HTTP_201_CREATED, response_model=schemas.UserOut
)
def admin_create_user(
    user: schemas.AdminCreateUser,
    db: Session = Depends(get_db),
    current_user=Depends(oauth2.require_role("Admin")),
):
    existing_user = (
        db.query(models.User).filter(models.User.email == user.email).first()
    )
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"User with email '{user.email}' already exists.",
        )

    role = db.query(models.Role).filter(models.Role.role == user.role).first()
    if not role:
        raise HTTPException(status_code=400, detail="Role not found")

    new_user = models.User(**user.dict(exclude={"role"}))
    new_user.role_id = role.id
    user.password = utils.hash(user.password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


@router.get("/admin", response_model=List[schemas.UserOut])
def admin_get_users_data(
    db: Session = Depends(get_db),
    current_user=Depends(oauth2.require_role("Admin")),
):
    return db.query(models.User).all()


@router.put("/admin/{id}", response_model=schemas.UserOut)
def admin_update_user(
    id: int,
    updated_user: schemas.AdminUpdateUser,
    db: Session = Depends(get_db),
    current_user=Depends(oauth2.require_role("Admin")),
):
    user_query = db.query(models.User).filter(models.User.id == id)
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
    current_user=Depends(oauth2.require_role("Admin")),
):
    user_query = db.query(models.User).filter(models.User.id == id)
    user = user_query.first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="This user doesn't exist",
        )
    user_query.delete(synchronize_session=False)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/profile", response_model=schemas.UserOut)
def get_user_data_by_id(
    db: Session = Depends(get_db),
    current_user: int = Depends(oauth2.get_current_user),
):
    user = db.query(models.User).filter(models.User.id == current_user.id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.put("/{id}", response_model=schemas.UserOut)
def user_update(
    id: int,
    updated_data: schemas.UserUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(oauth2.get_current_user),
):
    user_query = db.query(models.User).filter(models.User.id == id)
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

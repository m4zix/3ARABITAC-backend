from typing import List
from fastapi import APIRouter, Depends, Response, status, HTTPException
from sqlalchemy.orm import Session
import app.db.database as database
from app.core.security import roles
from app.schemas.role import Role, RoleCreate, UpdateRole
from app.models import role as RoleModel

router = APIRouter(tags=["Roles"])


@router.get("/roles", response_model=List[Role])
def get_roles(
    db: Session = Depends(database.get_db),
    current_user=Depends(roles.require_role("admin")),
):
    return db.query(RoleModel.Role).all()


@router.post("/roles", status_code=status.HTTP_201_CREATED, response_model=Role)
def add_role(
    role: RoleCreate,
    db: Session = Depends(database.get_db),
    current_user=Depends(roles.require_role("admin")),
):
    exist = db.query(RoleModel.Role).filter(RoleModel.Role.role == role.role).first()
    if exist:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Role already exist"
        )
    new_role = RoleModel.Role(**role.dict())
    db.add(new_role)
    db.commit()
    db.refresh(new_role)
    return new_role


@router.delete("/roles/{id}")
def delete_role(
    id: int,
    db: Session = Depends(database.get_db),
    current_user=Depends(roles.require_role("admin")),
):
    role_query = db.query(RoleModel.Role).filter(RoleModel.Role.id == id)
    role = role_query.first()
    if role is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="This role doesn't exist",
        )
    role_query.delete(synchronize_session=False)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/roles/{id}")
def update_role(
    id: int,
    updated_role: UpdateRole,
    db: Session = Depends(database.get_db),
    current_user=Depends(roles.require_role("admin")),
):
    role_query = db.query(RoleModel.Role).filter(RoleModel.Role.id == id)
    role = role_query.first()
    if role is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="This role doesn't exist",
        )
    data = updated_role.dict(exclude_unset=True)
    if not data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided to update",
        )
    role_query.update(data, synchronize_session=False)
    db.commit()
    db.refresh(role)
    return role

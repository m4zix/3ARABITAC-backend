from typing import List
from fastapi import Response, status, HTTPException, Depends, APIRouter
from app.models.reservation import Reservation
from app.schemas.reservation import ReservationOut
from app.core.security import roles
from sqlalchemy.orm import Session
from app.db.database import get_db

router = APIRouter(prefix="/reservations", tags=["Reservations"])


@router.get("/user", response_model=List[ReservationOut])
def get_user_reservations(
    db: Session = Depends(get_db),
    current_user=Depends(roles.get_current_user),
):
    reservations = (
        db.query(Reservation).filter(Reservation.user_id == current_user.id).all()
    )
    return reservations


@router.get("/", response_model=List[ReservationOut])
def get_reservations(
    db: Session = Depends(get_db),
    current_user=Depends(roles.require_role("admin")),
):
    return db.query(Reservation).all()


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_reservation(
    id: int,
    db: Session = Depends(get_db),
    current_user=Depends(roles.require_role("admin")),
):
    reservation_query = db.query(Reservation).filter(Reservation.id == id)
    reservation = reservation_query.first()

    if reservation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="This reservation doesn't exist",
        )

    reservation_query.delete(synchronize_session=False)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

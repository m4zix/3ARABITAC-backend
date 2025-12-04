from typing import List
from fastapi import Response, status, HTTPException, Depends, APIRouter
import models
import schemas
import oauth2
from sqlalchemy.orm import Session
from database import get_db

router = APIRouter(prefix="/reservations", tags=["Reservations"])


@router.get("/user", response_model=List[schemas.ReservationOut])
def get_user_reservations(
    db: Session = Depends(get_db),
    current_user=Depends(oauth2.get_current_user),
):
    reservations = (
        db.query(models.Reservation)
        .filter(models.Reservation.user_id == current_user.id)
        .all()
    )
    return reservations


@router.get("/", response_model=List[schemas.ReservationOut])
def get_reservations(
    db: Session = Depends(get_db),
    current_user=Depends(oauth2.require_role("Admin")),
):
    return db.query(models.Reservation).all()


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_reservation(
    id: int,
    db: Session = Depends(get_db),
    current_user=Depends(oauth2.require_role("Admin")),
):
    reservation_query = db.query(models.Reservation).filter(models.Reservation.id == id)
    reservation = reservation_query.first()

    if reservation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="This reservation doesn't exist",
        )

    reservation_query.delete(synchronize_session=False)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

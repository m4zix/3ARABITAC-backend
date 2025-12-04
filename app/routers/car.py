from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session
from typing import List, Optional

import models
import schemas
import oauth2
from database import get_db

router = APIRouter(prefix="/cars", tags=["Cars"])


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.CarOut)
def add_car(
    car: schemas.CarCreate,
    db: Session = Depends(get_db),
    current_user=Depends(oauth2.require_role("Admin")),
):
    new_car = models.Car(**car.dict(exclude={"images"}))
    db.add(new_car)
    db.commit()

    for img in car.images:
        car_image = models.CarImage(car_id=new_car.id, img_url=img.img_url)
        db.add(car_image)

    db.commit()
    db.refresh(new_car)
    return new_car


@router.post(
    "/rent", status_code=status.HTTP_201_CREATED, response_model=schemas.ReservationOut
)
def rent_car(
    reservation: schemas.ReservationCreate,
    db: Session = Depends(get_db),
    current_user=Depends(oauth2.get_current_user),
):
    user = db.query(models.User).filter(models.User.id == reservation.user_id).first()
    if not user:
        raise HTTPException(
            status_code=404, detail=f"User with id {reservation.user_id} not found"
        )

    car = db.query(models.Car).filter(models.Car.id == reservation.car_id).first()
    if not car:
        raise HTTPException(
            status_code=404, detail=f"Car with id {reservation.car_id} not found"
        )

    if not car.is_available:
        raise HTTPException(
            status_code=400, detail=f"Car with id {reservation.car_id} is not available"
        )

    new_reservation = models.Reservation(**reservation.dict())
    db.add(new_reservation)

    car.is_available = False

    db.commit()
    db.refresh(new_reservation)
    return new_reservation


@router.get("/{id}", response_model=schemas.CarOut)
def get_car_by_id(
    id: int,
    db: Session = Depends(get_db),
    current_user=Depends(oauth2.get_current_user),
):
    car = db.query(models.Car).filter(models.Car.id == id).first()
    if car is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="This car doesn't exist",
        )
    return car


@router.put("/{id}", response_model=schemas.CarOut)
def update_car(
    id: int,
    updated_car: schemas.CarUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(oauth2.require_role("Admin")),
):
    car_query = db.query(models.Car).filter(models.Car.id == id)
    car = car_query.first()

    if car is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="This car doesn't exist",
        )

    data = updated_car.dict(exclude_unset=True)

    if not data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided to update",
        )

    car_query.update(data, synchronize_session=False)
    db.commit()
    db.refresh(car)
    return car


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_car(
    id: int,
    db: Session = Depends(get_db),
    current_user=Depends(oauth2.require_role("Admin")),
):
    car_query = db.query(models.Car).filter(models.Car.id == id)
    car = car_query.first()

    if car is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="This car doesn't exist",
        )

    car_query.delete(synchronize_session=False)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/", response_model=List[schemas.CarOut])
def get_cars(
    db: Session = Depends(get_db),
    current_user=Depends(oauth2.get_current_user),
    limit: Optional[int] = None,
    skip: int = 0,
    is_available: Optional[bool] = None,
    brand: Optional[str] = None,
    model: Optional[str] = None,
    year: Optional[int] = None,
    status: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    sort_price: Optional[str] = None,  # "asc" or "desc"
):
    cars_query = db.query(models.Car)

    if is_available is not None:
        cars_query = cars_query.filter(models.Car.is_available == is_available)

    if brand:
        cars_query = cars_query.filter(models.Car.brand.ilike(f"%{brand}%"))

    if model:
        cars_query = cars_query.filter(models.Car.model.ilike(f"%{model}%"))

    if year:
        cars_query = cars_query.filter(models.Car.year == year)

    if status:
        cars_query = cars_query.filter(models.Car.status == status)

    if min_price is not None:
        cars_query = cars_query.filter(models.Car.price >= min_price)

    if max_price is not None:
        cars_query = cars_query.filter(models.Car.price <= max_price)

    if sort_price == "asc":
        cars_query = cars_query.order_by(models.Car.price.asc())
    elif sort_price == "desc":
        cars_query = cars_query.order_by(models.Car.price.desc())

    cars = cars_query.offset(skip).limit(limit).all()

    return cars

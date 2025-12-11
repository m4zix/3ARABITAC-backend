from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.car import Car
from app.models.user import User
from app.models.reservation import Reservation
from app.models.car_image import CarImage
from app.schemas.car import CarCreate, CarOut, CarUpdate
from app.schemas.reservation import ReservationOut, ReservationCreate

from app.core.security import roles
from app.db.database import get_db

router = APIRouter(prefix="/cars", tags=["Cars"])


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=CarOut)
def add_car(
    car: CarCreate,
    db: Session = Depends(get_db),
    current_user=Depends(roles.require_role("admin")),
):
    new_car = Car(**car.dict(exclude={"images"}))
    db.add(new_car)
    db.commit()

    for img in car.images:
        car_image = CarImage(car_id=new_car.id, img_url=img.img_url)
        db.add(car_image)

    db.commit()
    db.refresh(new_car)
    return new_car


@router.post(
    "/rent", status_code=status.HTTP_201_CREATED, response_model=ReservationOut
)
def rent_car(
    reservation: ReservationCreate,
    db: Session = Depends(get_db),
    current_user=Depends(roles.get_current_user),
):
    user = db.query(User).filter(User.id == current_user.id).first()
    if not user:
        raise HTTPException(
            status_code=404, detail=f"User with id {reservation.user_id} not found"
        )

    car = db.query(Car).filter(Car.id == reservation.car_id).first()
    if not car:
        raise HTTPException(
            status_code=404, detail=f"Car with id {reservation.car_id} not found"
        )

    if not car.is_available:
        raise HTTPException(
            status_code=400, detail=f"Car with id {reservation.car_id} is not available"
        )

    new_reservation = Reservation(**reservation.dict())
    new_reservation.user_id = current_user.id
    db.add(new_reservation)

    car.is_available = False

    db.commit()
    db.refresh(new_reservation)
    return new_reservation


@router.get("/{id}", response_model=CarOut)
def get_car_by_id(
    id: int,
    db: Session = Depends(get_db),
    current_user=Depends(roles.get_current_user),
):
    car = db.query(Car).filter(Car.id == id).first()
    if car is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="This car doesn't exist",
        )
    return car


@router.put("/{id}", response_model=CarOut)
def update_car(
    id: int,
    updated_car: CarUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(roles.require_role("admin")),
):
    car_query = db.query(Car).filter(Car.id == id)
    car = car_query.first()

    if car is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="This car doesn't exist",
        )

    data = updated_car.dict(exclude={"images"}, exclude_unset=True)
    imagesData = updated_car.dict(exclude_unset=True)
    if imagesData.get("images"):
        for img in imagesData["images"]:
            car_image = CarImage(car_id=car.id, img_url=img["img_url"])
            db.add(car_image)

    if not imagesData:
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
    current_user=Depends(roles.require_role("admin")),
):
    car_query = db.query(Car).filter(Car.id == id)
    car = car_query.first()

    if car is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="This car doesn't exist",
        )

    car_query.delete(synchronize_session=False)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/", response_model=List[CarOut])
def get_cars(
    db: Session = Depends(get_db),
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
    cars_query = db.query(Car)

    if is_available is not None:
        cars_query = cars_query.filter(Car.is_available == is_available)

    if brand:
        cars_query = cars_query.filter(Car.brand.ilike(f"%{brand}%"))

    if model:
        cars_query = cars_query.filter(Car.model.ilike(f"%{model}%"))

    if year:
        cars_query = cars_query.filter(Car.year == year)

    if status:
        cars_query = cars_query.filter(Car.status == status)

    if min_price is not None:
        cars_query = cars_query.filter(Car.price >= min_price)

    if max_price is not None:
        cars_query = cars_query.filter(Car.price <= max_price)

    if sort_price == "asc":
        cars_query = cars_query.order_by(Car.price.asc())
    elif sort_price == "desc":
        cars_query = cars_query.order_by(Car.price.desc())

    cars = cars_query.offset(skip).limit(limit).all()

    return cars

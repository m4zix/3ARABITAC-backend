from pydantic import BaseModel


class CarImageBase(BaseModel):
    img_url: str


class CarImageCreate(CarImageBase):
    pass


class CarImageOut(CarImageBase):
    id: int

    class Config:
        from_attributes = True

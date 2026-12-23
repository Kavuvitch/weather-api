
from sqlalchemy import select
from sqlalchemy.orm import Session

from models import City
from schemas import CityCreate, CityUpdate


# CREATE
def create_city(db: Session, city: CityCreate):
    new_city = City(
        name=city.name,
        country=city.country,
        latitude=city.latitude,
        longitude=city.longitude,
    )

    db.add(new_city)
    db.commit()
    db.refresh(new_city)

    return new_city


# READ ALL
def get_cities(db: Session):
    return db.scalars(
        select(City).order_by(City.id)
    ).all()


# READ ONE
def get_city(db: Session, city_id: int):
    return db.get(City, city_id)


# UPDATE
def update_city(
    db: Session,
    city: City,
    city_data: CityCreate
):
    city.name = city_data.name
    city.country = city_data.country
    city.latitude = city_data.latitude
    city.longitude = city_data.longitude

    db.commit()
    db.refresh(city)

    return city


# PARTIAL UPDATE
def patch_city(
    db: Session,
    city: City,
    city_data: CityUpdate
):
    update_data = city_data.model_dump(
        exclude_unset=True
    )

    for field, value in update_data.items():
        setattr(city, field, value)

    db.commit()
    db.refresh(city)

    return city


# DELETE
def delete_city(db: Session, city: City):
    db.delete(city)
    db.commit()

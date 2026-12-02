#car form to car rent and buy 
import json
from pathlib import Path

from fastapi import FastAPI  # type: ignore[import-not-found]
from fastapi import HTTPException   # type: ignore[import-not-found]
from pydantic import BaseModel  # type: ignore[import-not-found]
import uvicorn  # type: ignore[import-not-found]

app = FastAPI()
VEHICLES_FILE = Path(__file__).with_name("cars.json")


class Car:
    def __init__(self, make: str, model: str, year: int, price: int, car_plate: str, color: str, status: bool):
        self.make = make
        self.model = model
        self.year = year
        self.price = price
        self.car_plate = car_plate
        self.color = color
        self.status = status
    def to_dict(self):
        return {
            "make": self.make,
            "model": self.model,
            "year": self.year,
            "price": self.price,
            "car_plate": self.car_plate,
            "color": self.color,
            "status": self.status
        }

    def display_info(self):
        print(f"Car Make: {self.make}")
        print(f"Model: {self.model}")
        print(f"Year: {self.year}")
        print(f"Price: ${self.price}")
        print(f"Car Plate: {self.car_plate}")  
        print(f"Color: {self.color}")
        print(f"Status: {'Available' if self.status else 'Not Available'}")


class CarRegistration(BaseModel):
    make: str
    model: str
    year: int
    price: float
    car_plate: str
    color: str


# test
car = Car("Toyota", "Camry", 2020, 25000, "ABC123", "Blue", True)


@app.get("/")
def read_root():
    return {"message": "Welcome to the Car API"}


@app.get("/get-car-info")
def get_car_info():
    return car.to_dict()


@app.post("/post", status_code=201)
def post_request(data: CarRegistration):
    make = data.make.strip()
    model = data.model.strip()
    plate = data.car_plate.strip().upper()
    color = data.color.strip()

    if not make or not model or not plate or not color:
        raise HTTPException(
            status_code=400,
            detail="Preencha todos os dados do veículo."
        )

    if data.year <= 0 or data.price <= 0:
        raise HTTPException(
            status_code=400,
            detail="Ano e preço devem ser maiores que zero."
        )

    with VEHICLES_FILE.open("r", encoding="utf-8") as file:
        vehicles = json.load(file)

    if any(
        str(vehicle.get("car_plate", "")).upper() == plate
        for vehicle in vehicles
    ):
        raise HTTPException(
            status_code=409,
            detail="Já existe um veículo cadastrado com essa placa."
        )

    vehicle = {
        "id": max((item.get("id", 0) for item in vehicles), default=0) + 1,
        "name": f"{make} {model}",
        "make": make,
        "model": model,
        "year": data.year,
        "price": data.price,
        "car_plate": plate,
        "color": color,
        "status": True
    }
    vehicles.append(vehicle)

    with VEHICLES_FILE.open("w", encoding="utf-8") as file:
        json.dump(vehicles, file, indent=4, ensure_ascii=False)

    return {
        "message": "Veículo cadastrado com sucesso!",
        "vehicle": vehicle
    }

if __name__ == "__main__":
    car.display_info()
    uvicorn.run(app, host="127.0.0.1", port=8001)
 
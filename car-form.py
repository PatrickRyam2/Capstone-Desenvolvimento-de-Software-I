#car form to car rent and buy 
from fastapi import FastAPI  # type: ignore[import-not-found]
import uvicorn  # type: ignore[import-not-found]

app = FastAPI()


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


# test
car = Car("Toyota", "Camry", 2020, 25000, "ABC123", "Blue", True)


@app.get("/")
def read_root():
    return {"message": "Welcome to the Car API"}


@app.get("/get-car-info")
def get_car_info():
    return car.to_dict()


if __name__ == "__main__":
    car.display_info()
    uvicorn.run(app, host="127.0.0.1", port=8000)
 
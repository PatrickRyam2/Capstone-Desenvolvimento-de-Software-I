#take the class vendedores.py and import it to this file
#take the class veiculo.py and import it to this file
#take the form-client.py and import it to this file
import json
import importlib.util
from datetime import date
from pathlib import Path
from typing import Any, Mapping
import uvicorn  # type: ignore[import-not-found]
import vendedores
from fastapi import FastAPI, HTTPException  # type: ignore[import-not-found]
from pydantic import BaseModel  # type: ignore[import-not-found]

app = FastAPI()
VEHICLES_FILE = Path(__file__).with_name("cars.json")

def _load_class_from_file(module_name: str, class_name: str, file_name: str):
    module_path = Path(__file__).with_name(file_name)
    spec = importlib.util.spec_from_file_location(module_name, module_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load {file_name}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return getattr(module, class_name)


Car = _load_class_from_file("car_form", "Car", "car-form.py")
Client = _load_class_from_file("form_client", "Client", "form-client.py")
class BuyVeihicle:
    def __init__(self, client: Any, car: Any, vendedor: Mapping[str, Any], id: int, buy_date: str, price: float, discount: float, fiscal_note:bool, date_return:str):
        self.id = id
        self.client = client
        self.car = car
        self.vendedor = vendedor
        self.buy_date = buy_date
        self.price=price
        self.discount=discount
        self.fiscal_note=fiscal_note
        self.date_return=date_return

    def display_info(self):
        print(f"Purchase ID: {self.id}")
        print("Client Information:")
        self.client.display_info()
        print("\nCar Information:")
        self.car.display_info()
        print("\nVendedor Information:")
        print(f"Name: {self.vendedor.get('nome', 'N/A')}")
        print(f"CPF: {self.vendedor.get('cpf', 'N/A')}")
        print(f"Phone: {self.vendedor.get('telefone', 'N/A')}")
        print(f"Email: {self.vendedor.get('email', 'N/A')}")
        print(f"Commission: {self.vendedor.get('percentual_comissao', 'N/A')}%")
        print(f"Status: {self.vendedor.get('status', 'N/A')}")
        print(f"\nBuy Date: {self.buy_date}")
        print(f"Price: {self.price}")


class PurchaseRequest(BaseModel):
    cliente: str
    email: str
    telefone: str
    endereco: str
    placa: str
    valor: float


@app.get("/")
def read_root():
    return {"message": "Welcome to the Buy Vehicle API"}

#test
if not vendedores.vendedores:
    raise RuntimeError("Cadastre pelo menos um vendedor antes de registrar uma compra.")

buy_vehicle = BuyVeihicle(
    client=Client("John Doe", "john.doe@example.com", "123-456-7890", "123 Main St"),
    car=Car("Toyota", "Camry", 2020, 25000, "ABC123", "Blue", True),
    vendedor=vendedores.vendedores[0],
    id=1,
    buy_date="2023-10-01",
    price=25000.0,
    discount=0.1,
    fiscal_note=True,
    date_return="2023-10-15"
)
buy_vehicle.display_info()

compras = {buy_vehicle.id: buy_vehicle}


def purchase_to_dict(purchase):
    return {
        "purchase_id": purchase.id,
        "client": {
            "name": purchase.client.name,
            "email": purchase.client.email,
            "phone": purchase.client.phone,
            "address": purchase.client.address
        },
        "car": {
            "make": purchase.car.make,
            "model": purchase.car.model,
            "year": purchase.car.year,
            "price": purchase.car.price,
            "license_plate": purchase.car.car_plate,
            "color": purchase.car.color,
            "is_available": purchase.car.status
        },
        "vendedor": {
            "name": purchase.vendedor.get("nome", "N/A"),
            "cpf": purchase.vendedor.get("cpf", "N/A"),
            "phone": purchase.vendedor.get("telefone", "N/A"),
            "email": purchase.vendedor.get("email", "N/A"),
            "commission_percentage": purchase.vendedor.get(
                "percentual_comissao", "N/A"
            ),
            "status": purchase.vendedor.get("status", "N/A")
        },
        "buy_date": purchase.buy_date,
        "price": purchase.price,
        "discount": purchase.discount
    }


@app.post("/purchase", status_code=201)
def register_purchase(data: PurchaseRequest):
    if not all(
        value.strip()
        for value in (
            data.cliente,
            data.email,
            data.telefone,
            data.endereco,
            data.placa
        )
    ):
        raise HTTPException(
            status_code=400,
            detail="Preencha todos os dados obrigatórios da compra."
        )

    if data.valor <= 0:
        raise HTTPException(
            status_code=400,
            detail="O valor deve ser maior que zero."
        )

    with VEHICLES_FILE.open("r", encoding="utf-8") as file:
        vehicles = json.load(file)

    plate = data.placa.strip().upper()
    vehicle = next(
        (
            item for item in vehicles
            if str(item.get("car_plate", "")).upper() == plate
        ),
        None
    )
    if vehicle is None:
        raise HTTPException(status_code=404, detail="Veículo não encontrado.")

    if not vehicle.get("status", True):
        raise HTTPException(
            status_code=409,
            detail="Este veículo não está disponível para compra."
        )

    if data.valor != float(vehicle["price"]):
        raise HTTPException(
            status_code=400,
            detail="O valor pago deve ser igual ao preço do veículo."
        )

    vendedor = next(
        (
            item for item in vendedores.vendedores
            if item.get("status", "").lower() == "ativo"
        ),
        None
    )
    if vendedor is None:
        raise HTTPException(
            status_code=400,
            detail="Cadastre um vendedor ativo antes de registrar a compra."
        )

    car = Car(
        vehicle.get("make", vehicle.get("name", "")),
        vehicle.get("model", ""),
        vehicle["year"],
        vehicle["price"],
        vehicle["car_plate"],
        vehicle.get("color", ""),
        vehicle.get("status", True)
    )
    client = Client(
        data.cliente.strip(),
        data.email.strip(),
        data.telefone.strip(),
        data.endereco.strip()
    )
    purchase_id = max(compras, default=0) + 1
    purchase = BuyVeihicle(
        client=client,
        car=car,
        vendedor=vendedor,
        id=purchase_id,
        buy_date=date.today().isoformat(),
        price=data.valor,
        discount=0.0
    )

    vehicle["status"] = False
    with VEHICLES_FILE.open("w", encoding="utf-8") as file:
        json.dump(vehicles, file, indent=4, ensure_ascii=False)
    compras[purchase_id] = purchase

    return {
        "mensagem": "Compra registrada com sucesso!",
        "compra": purchase_to_dict(purchase)
    }


@app.get("/purchase/{purchase_id}")
def read_purchase(purchase_id: int):
    purchase = compras.get(purchase_id)
    if purchase is None:
        raise HTTPException(status_code=404, detail="Compra não encontrada.")
    return purchase_to_dict(purchase)
    

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8002)


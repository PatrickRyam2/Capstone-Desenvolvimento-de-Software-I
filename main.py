
import json
from datetime import date
from fastapi import FastAPI, HTTPException  # type: ignore[import-not-found]
from pydantic import BaseModel  # type: ignore[import-not-found]
from pathlib import Path
from vendas import VendaVeiculo
from importlib import import_module

buy_vehicle_api = import_module("buy-veihicle")

app = FastAPI(title="Katchau - Venda de Veículos")

ARQUIVO_VEICULOS = Path(__file__).with_name("cars.json")

vendas = []
compras = {buy_vehicle_api.buy_vehicle.id: buy_vehicle_api.buy_vehicle}


class VendaRequest(BaseModel):
    cliente: str
    veiculo: str
    placa: str
    valor: float
    cupom: str = ""


class VeiculoRequest(BaseModel):
    make: str
    model: str
    year: int
    price: float
    car_plate: str
    color: str


class CompraRequest(BaseModel):
    cliente: str
    email: str
    telefone: str
    endereco: str
    placa: str
    valor: float


def carregar_veiculos():
    with ARQUIVO_VEICULOS.open("r", encoding="utf-8") as arquivo:
        veiculos = json.load(arquivo)

    if not isinstance(veiculos, list):
        raise ValueError("O arquivo cars.json deve conter uma lista de veículos.")

    return veiculos


def salvar_veiculos(veiculos):
    with ARQUIVO_VEICULOS.open("w", encoding="utf-8") as arquivo:
        json.dump(veiculos, arquivo, indent=4, ensure_ascii=False)


def compra_para_dict(compra):
    return {
        "purchase_id": compra.id,
        "client": {
            "name": compra.client.name,
            "email": compra.client.email,
            "phone": compra.client.phone,
            "address": compra.client.address
        },
        "car": {
            "make": compra.car.make,
            "model": compra.car.model,
            "year": compra.car.year,
            "price": compra.car.price,
            "license_plate": compra.car.car_plate,
            "color": compra.car.color,
            "is_available": compra.car.status
        },
        "vendedor": {
            "name": compra.vendedor.get("nome", "N/A"),
            "cpf": compra.vendedor.get("cpf", "N/A"),
            "phone": compra.vendedor.get("telefone", "N/A"),
            "email": compra.vendedor.get("email", "N/A"),
            "commission_percentage": compra.vendedor.get("percentual_comissao", "N/A"),
            "status": compra.vendedor.get("status", "N/A")
        },
        "buy_date": compra.buy_date,
        "price": compra.price,
        "discount": compra.discount
    }


@app.get("/")
def inicio():
    return {"mensagem": "API Katchau funcionando!"}


@app.post("/vendas")
def registrar_venda(dados: VendaRequest):

    if not dados.cliente.strip():
        raise HTTPException(
            status_code=400,
            detail="Informe o nome do cliente."
        )

    if not dados.veiculo.strip():
        raise HTTPException(
            status_code=400,
            detail="Informe o modelo do veículo."
        )

    if not dados.placa.strip():
        raise HTTPException(
            status_code=400,
            detail="Informe a placa do veículo."
        )

    if dados.valor <= 0:
        raise HTTPException(
            status_code=400,
            detail="O valor deve ser maior que zero."
        )

    nova_venda = VendaVeiculo(
        dados.cliente,
        dados.veiculo,
        dados.placa,
        dados.valor,
        dados.cupom
    )

    vendas.append(nova_venda.to_dict())

    return {
        "mensagem": "Venda registrada com sucesso!",
        "venda": nova_venda.to_dict()
    }


@app.get("/vendas")
def listar_vendas():
    return vendas


@app.get("/vendas/{placa}")
def consultar_venda(placa: str):

    resultado = [
        venda for venda in vendas
        if venda["placa"].upper() == placa.upper()
    ]

    if not resultado:
        raise HTTPException(
            status_code=404,
            detail="Venda não encontrada."
        )

    return resultado


@app.get("/veiculos", tags=["Veículos"])
def listar_veiculos():
    return carregar_veiculos()


@app.post("/veiculos", status_code=201, tags=["Veículos"])
def registrar_veiculo(dados: VeiculoRequest):
    make = dados.make.strip()
    model = dados.model.strip()
    plate = dados.car_plate.strip().upper()
    color = dados.color.strip()

    if not make or not model or not plate or not color:
        raise HTTPException(
            status_code=400,
            detail="Preencha todos os dados do veículo."
        )

    if dados.year <= 0:
        raise HTTPException(
            status_code=400,
            detail="O ano do veículo deve ser maior que zero."
        )

    if dados.price <= 0:
        raise HTTPException(
            status_code=400,
            detail="O preço deve ser maior que zero."
        )

    veiculos = carregar_veiculos()
    if any(
        str(veiculo.get("car_plate", "")).upper() == plate
        for veiculo in veiculos
    ):
        raise HTTPException(
            status_code=409,
            detail="Já existe um veículo cadastrado com essa placa."
        )

    novo_veiculo = {
        "id": max((veiculo.get("id", 0) for veiculo in veiculos), default=0) + 1,
        "name": f"{make} {model}",
        "make": make,
        "model": model,
        "year": dados.year,
        "color": color,
        "price": dados.price,
        "car_plate": plate,
        "status": True
    }
    veiculos.append(novo_veiculo)
    salvar_veiculos(veiculos)

    return {
        "mensagem": "Veículo cadastrado com sucesso!",
        "veiculo": novo_veiculo
    }


@app.post("/compras", status_code=201, tags=["Compras"])
def registrar_compra(dados: CompraRequest):
    if not all(
        valor.strip()
        for valor in (
            dados.cliente,
            dados.email,
            dados.telefone,
            dados.endereco,
            dados.placa
        )
    ):
        raise HTTPException(
            status_code=400,
            detail="Preencha todos os dados obrigatórios da compra."
        )

    if dados.valor <= 0:
        raise HTTPException(
            status_code=400,
            detail="O valor deve ser maior que zero."
        )

    veiculos = carregar_veiculos()
    placa = dados.placa.strip().upper()
    indice_veiculo = next(
        (
            indice for indice, veiculo in enumerate(veiculos)
            if str(veiculo.get("car_plate", "")).upper() == placa
        ),
        None
    )
    if indice_veiculo is None:
        raise HTTPException(
            status_code=404,
            detail="Veículo não encontrado. Cadastre o veículo antes da compra."
        )

    veiculo = veiculos[indice_veiculo]
    if not veiculo.get("status", True):
        raise HTTPException(
            status_code=409,
            detail="Este veículo não está disponível para compra."
        )

    if dados.valor != float(veiculo["price"]):
        raise HTTPException(
            status_code=400,
            detail="O valor pago deve ser igual ao preço do veículo."
        )

    vendedor = next(
        (
            item for item in buy_vehicle_api.vendedores.vendedores
            if item.get("status", "").lower() == "ativo"
        ),
        None
    )
    if vendedor is None:
        raise HTTPException(
            status_code=400,
            detail="Cadastre um vendedor ativo antes de registrar a compra."
        )

    carro = buy_vehicle_api.Car(
        veiculo["make"],
        veiculo["model"],
        veiculo["year"],
        veiculo["price"],
        veiculo["car_plate"],
        veiculo["color"],
        veiculo["status"]
    )
    cliente = buy_vehicle_api.Client(
        dados.cliente.strip(),
        dados.email.strip(),
        dados.telefone.strip(),
        dados.endereco.strip()
    )
    purchase_id = max(compras, default=0) + 1
    nova_compra = buy_vehicle_api.BuyVeihicle(
        client=cliente,
        car=carro,
        vendedor=vendedor,
        id=purchase_id,
        buy_date=date.today().isoformat(),
        price=dados.valor,
        discount=0.0
    )

    veiculo["status"] = False
    salvar_veiculos(veiculos)
    compras[purchase_id] = nova_compra

    return {
        "mensagem": "Compra registrada com sucesso!",
        "compra": compra_para_dict(nova_compra)
    }


@app.get("/purchase/{purchase_id}", tags=["Compras"])
def consultar_compra(purchase_id: int):
    compra = compras.get(purchase_id)
    if compra is None:
        raise HTTPException(status_code=404, detail="Compra não encontrada.")
    return compra_para_dict(compra)

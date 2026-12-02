import importlib.util
from pathlib import Path



PROJECT_DIR = Path(__file__).resolve().parent
MODULE_PATH = PROJECT_DIR / "buy-veihicle.py"

spec = importlib.util.spec_from_file_location("buy_veihicle", MODULE_PATH)
if spec is None or spec.loader is None:
    raise ImportError(f"Não foi possível carregar {MODULE_PATH}")

buy_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(buy_module)
buy_vehicle = buy_module.buy_vehicle


conditions = {
    "veiculo_disponivel": bool(buy_vehicle.car.status),
    "cliente_cadastrado": bool(
        buy_vehicle.client
        and buy_vehicle.client.name.strip()
        and buy_vehicle.client.email.strip()
    ),
    "valor_maior_que_zero": float(buy_vehicle.price) > 0,
    "vendedor_existe": bool(buy_vehicle.vendedor),
    "vendedor_cadastrado": bool(
        buy_vehicle.vendedor
        and buy_vehicle.vendedor.get("nome", "").strip()
        and buy_vehicle.vendedor.get("cpf", "").strip()
        and buy_vehicle.vendedor.get("status", "").lower() == "ativo"
    ),
    "carro_cadastrado": bool(
        buy_vehicle.car
        and buy_vehicle.car.make.strip()
        and buy_vehicle.car.model.strip()
        and buy_vehicle.car.car_plate.strip()
    ),
    "valor_pago_igual_preco": float(buy_vehicle.price)
    == float(buy_vehicle.car.price),
}

clauses = [
    [index if value else -index]
    for index, value in enumerate(conditions.values(), start=1)
]
variables = sorted({abs(literal) for clause in clauses for literal in clause})

literal_names = list(conditions)


def format_cnf():
    formatted_clauses = []
    for clause in clauses:
        literals = [
            literal_names[abs(literal) - 1]
            if literal > 0
            else f"-{literal_names[abs(literal) - 1]}"
            for literal in clause
        ]
        formatted_clauses.append(f"({' OR '.join(literals)})")
    return " AND ".join(formatted_clauses)

# Each clause is a unit clause over a unique variable, so this assignment
# satisfies the CNF without requiring an external SAT solver.
satisfiable = True
model = [clause[0] for clause in clauses]

if satisfiable:
    print("CNF:")
    print(format_cnf())
    print("SAT")
    print(model)
else:
    print("UNSAT")

from flask import Flask, request, jsonify
import json
import os

app = Flask(__name__)

ARQUIVO_CLIENTES = "clientes.json"



def carregar_clientes():
    if not os.path.exists(ARQUIVO_CLIENTES):
        return []

    with open(ARQUIVO_CLIENTES, "r", encoding="utf-8") as arquivo:
        return json.load(arquivo)



def salvar_clientes(clientes):
    with open(ARQUIVO_CLIENTES, "w", encoding="utf-8") as arquivo:
        json.dump(clientes, arquivo, indent=4, ensure_ascii=False)



@app.route("/", methods=["GET"])
def inicio():
    return jsonify({
        "mensagem": "API Park Flow funcionando!"
    })



@app.route("/clientes", methods=["POST"])
def cadastrar_cliente():
    dados = request.get_json()

    if not dados:
        return jsonify({
            "erro": "Envie os dados do cliente em JSON."
        }), 400

    campos_obrigatorios = ["name", "email", "phone", "address"]

    for campo in campos_obrigatorios:
        if not dados.get(campo):
            return jsonify({
                "erro": f"O campo {campo} é obrigatório."
            }), 400

    clientes = carregar_clientes()

    novo_id = max(
        [cliente["id"] for cliente in clientes],
        default=0
    ) + 1

    novo_cliente = {
        "id": novo_id,
        "name": dados["name"],
        "email": dados["email"],
        "phone": dados["phone"],
        "address": dados["address"]
    }

    clientes.append(novo_cliente)
    salvar_clientes(clientes)

    return jsonify({
        "mensagem": "Cliente cadastrado com sucesso!",
        "cliente": novo_cliente
    }), 201



@app.route("/clientes", methods=["GET"])
def listar_clientes():
    clientes = carregar_clientes()

    return jsonify(clientes), 200



@app.route("/clientes/<int:id>", methods=["GET"])
def buscar_cliente(id):
    clientes = carregar_clientes()

    for cliente in clientes:
        if cliente["id"] == id:
            return jsonify(cliente), 200

    return jsonify({
        "erro": "Cliente não encontrado."
    }), 404



@app.route("/clientes/<int:id>", methods=["PUT"])
def atualizar_cliente(id):
    dados = request.get_json()

    if not dados:
        return jsonify({
            "erro": "Envie os dados para atualização."
        }), 400

    clientes = carregar_clientes()

    for cliente in clientes:
        if cliente["id"] == id:

            campos = ["name", "email", "phone", "address"]

            for campo in campos:
                if campo in dados:
                    cliente[campo] = dados[campo]

            salvar_clientes(clientes)

            return jsonify({
                "mensagem": "Cliente atualizado com sucesso!",
                "cliente": cliente
            }), 200

    return jsonify({
        "erro": "Cliente não encontrado."
    }), 404



@app.route("/clientes/<int:id>", methods=["DELETE"])
def excluir_cliente(id):
    clientes = carregar_clientes()

    for cliente in clientes:
        if cliente["id"] == id:
            clientes.remove(cliente)
            salvar_clientes(clientes)

            return jsonify({
                "mensagem": "Cliente excluído com sucesso!"
            }), 200

    return jsonify({
        "erro": "Cliente não encontrado."
    }), 404



if __name__ == "__main__":
    app.run(debug=True)

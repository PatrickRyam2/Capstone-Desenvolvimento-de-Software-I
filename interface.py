
import customtkinter as ctk  # type: ignore[import-not-found]
import requests  # type: ignore[import-not-found]
from tkinter import messagebox

API_URL = "http://127.0.0.1:8000"
CAR_API_URL = "http://127.0.0.1:8001"
BUY_API_URL = "http://127.0.0.1:8002"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


def parse_valor(texto):
    texto = texto.strip()
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    return float(texto)


def consultar_historico():

    try:
        resposta = requests.get(
            f"{API_URL}/vendas",
            timeout=10
        )

        resposta.raise_for_status()
        lista_vendas = resposta.json()

        janela = ctk.CTkToplevel(app)
        janela.title("Katchau - Histórico")
        janela.geometry("750x520")
        janela.configure(fg_color="#1E1E1E")

        titulo = ctk.CTkLabel(
            janela,
            text="HISTÓRICO DE VENDAS",
            font=("Arial", 24, "bold"),
            text_color="#FFFFFF"
        )
        titulo.pack(pady=20)

        texto = ctk.CTkTextbox(
            janela,
            width=680,
            height=400,
            font=("Arial", 14)
        )
        texto.pack(padx=20, pady=10)

        if not lista_vendas:
            texto.insert("end", "Nenhuma venda registrada.")
        else:
            for venda in lista_vendas:
                texto.insert(
                    "end",
                    f"Cliente: {venda['cliente']}\n"
                    f"Veículo: {venda['veiculo']}\n"
                    f"Placa: {venda['placa']}\n"
                    f"Valor: R$ {venda['valor']:.2f}\n"
                    f"Cupom: {venda['cupom'] or 'Não informado'}\n"
                    "----------------------------------------\n"
                )

        texto.configure(state="disabled")

    except requests.exceptions.RequestException as erro:
        print("Erro ao consultar API:", erro)

        messagebox.showerror(
            "Erro",
            "Não foi possível consultar a API FastAPI."
        )


def abrir_venda():

    janela = ctk.CTkToplevel(app)
    janela.title("Katchau - Vender Veículo")
    janela.geometry("500x600")
    janela.configure(fg_color="#1E1E1E")
    janela.grab_set()

    titulo = ctk.CTkLabel(
        janela,
        text="VENDER VEÍCULO",
        font=("Arial", 24, "bold"),
        text_color="#FFFFFF"
    )
    titulo.pack(pady=25)

    campos = {}

    dados_campos = [
        ("Nome do cliente", "cliente"),
        ("Modelo do veículo", "veiculo"),
        ("Placa", "placa"),
        ("Valor (R$)", "valor"),
        ("Cupom de desconto", "cupom")
    ]

    for rotulo, chave in dados_campos:

        campo_label = ctk.CTkLabel(
            janela,
            text=rotulo,
            font=("Arial", 14),
            text_color="#FFFFFF"
        )
        campo_label.pack(pady=(10, 2))

        campo = ctk.CTkEntry(
            janela,
            width=350,
            height=40,
            placeholder_text=rotulo
        )
        campo.pack()

        campos[chave] = campo

    def registrar():

        cliente = campos["cliente"].get().strip()
        veiculo = campos["veiculo"].get().strip()
        placa = campos["placa"].get().strip()
        valor_texto = campos["valor"].get().strip()
        cupom = campos["cupom"].get().strip()

        if not cliente or not veiculo or not placa or not valor_texto:
            messagebox.showwarning(
                "Atenção",
                "Preencha todos os campos obrigatórios."
            )
            return

        try:
            valor = parse_valor(valor_texto)
        except ValueError:
            messagebox.showerror(
                "Erro",
                "Informe um valor numérico válido."
            )
            return

        dados = {
            "cliente": cliente,
            "veiculo": veiculo,
            "placa": placa,
            "valor": valor,
            "cupom": cupom
        }

        try:
            resposta = requests.post(
                f"{API_URL}/vendas",
                json=dados,
                timeout=10
            )

            resposta.raise_for_status()

            resultado = resposta.json()

            messagebox.showinfo(
                "Sucesso",
                resultado["mensagem"]
            )

            janela.destroy()

        except requests.exceptions.HTTPError as erro:
            try:
                mensagem = resposta.json().get(
                    "detail",
                    "Não foi possível registrar a venda."
                )
            except ValueError:
                mensagem = "Erro ao processar a resposta da API."

            messagebox.showerror("Erro", mensagem)

        except requests.exceptions.RequestException as erro:
            print("Erro de conexão:", erro)

            messagebox.showerror(
                "Erro",
                "Não foi possível conectar à API FastAPI."
            )

    botao = ctk.CTkButton(
        janela,
        text="REGISTRAR VENDA",
        width=350,
        height=45,
        fg_color="#C62828",
        hover_color="#8E0000",
        font=("Arial", 15, "bold"),
        command=registrar
    )
    botao.pack(pady=30)


def abrir_cadastro_veiculo():
    janela = ctk.CTkToplevel(app)
    janela.title("Katchau - Cadastro de Veículos")
    janela.geometry("500x700")
    janela.configure(fg_color="#1E1E1E")
    janela.grab_set()

    ctk.CTkLabel(
        janela,
        text="CADASTRAR VEÍCULO",
        font=("Arial", 24, "bold"),
        text_color="#FFFFFF"
    ).pack(pady=20)

    campos = {}
    dados_campos = [
        ("Marca", "make"),
        ("Modelo", "model"),
        ("Ano", "year"),
        ("Preço (R$)", "price"),
        ("Placa", "car_plate"),
        ("Cor", "color")
    ]

    for rotulo, chave in dados_campos:
        ctk.CTkLabel(
            janela,
            text=rotulo,
            font=("Arial", 14),
            text_color="#FFFFFF"
        ).pack(pady=(7, 2))
        campo = ctk.CTkEntry(
            janela,
            width=350,
            height=38,
            placeholder_text=rotulo
        )
        campo.pack()
        campos[chave] = campo

    def registrar():
        dados = {
            chave: campo.get().strip()
            for chave, campo in campos.items()
        }
        if not all(dados.values()):
            messagebox.showwarning("Atenção", "Preencha todos os campos.")
            return

        try:
            dados["year"] = int(dados["year"])
            dados["price"] = parse_valor(dados["price"])
        except ValueError:
            messagebox.showerror(
                "Erro",
                "Informe um ano e um preço válidos."
            )
            return

        try:
            resposta = requests.post(
                f"{CAR_API_URL}/post",
                json=dados,
                timeout=10
            )
            resposta.raise_for_status()
            resultado = resposta.json()
            messagebox.showinfo(
                "Sucesso",
                resultado.get("message", "Veículo cadastrado com sucesso.")
            )
            janela.destroy()

        except requests.exceptions.HTTPError:
            try:
                mensagem = resposta.json().get(
                    "detail",
                    "Não foi possível cadastrar o veículo."
                )
            except ValueError:
                mensagem = "Erro ao processar a resposta da API."
            messagebox.showerror("Erro", mensagem)

        except requests.exceptions.RequestException as erro:
            print("Erro de conexão com a API de veículos:", erro)
            messagebox.showerror(
                "Erro",
                "Não foi possível conectar à API de veículos na porta 8001."
            )

    ctk.CTkButton(
        janela,
        text="CADASTRAR VEÍCULO",
        width=350,
        height=45,
        fg_color="#C62828",
        hover_color="#8E0000",
        font=("Arial", 15, "bold"),
        command=registrar
    ).pack(pady=22)


def abrir_compra():
    try:
        resposta = requests.get(f"{API_URL}/veiculos", timeout=10)
        resposta.raise_for_status()
        veiculos = [
            veiculo for veiculo in resposta.json()
            if veiculo.get("car_plate") and veiculo.get("status", True)
        ]
    except requests.exceptions.RequestException as erro:
        print("Erro ao consultar veículos:", erro)
        messagebox.showerror(
            "Erro",
            "Não foi possível carregar os veículos disponíveis."
        )
        return

    if not veiculos:
        messagebox.showwarning(
            "Atenção",
            "Não há veículos disponíveis. Cadastre um veículo antes da compra."
        )
        return

    janela = ctk.CTkToplevel(app)
    janela.title("Katchau - Compra de Veículos")
    janela.geometry("520x750")
    janela.configure(fg_color="#1E1E1E")
    janela.grab_set()

    ctk.CTkLabel(
        janela,
        text="REGISTRAR COMPRA",
        font=("Arial", 24, "bold"),
        text_color="#FFFFFF"
    ).pack(pady=20)

    campos = {}
    dados_campos = [
        ("Nome do cliente", "cliente"),
        ("E-mail", "email"),
        ("Telefone", "telefone"),
        ("Endereço", "endereco")
    ]

    for rotulo, chave in dados_campos:
        ctk.CTkLabel(
            janela,
            text=rotulo,
            font=("Arial", 14),
            text_color="#FFFFFF"
        ).pack(pady=(7, 2))
        campo = ctk.CTkEntry(
            janela,
            width=350,
            height=38,
            placeholder_text=rotulo
        )
        campo.pack()
        campos[chave] = campo

    opcoes_veiculos = {
        (
            f"{veiculo['car_plate']} | "
            f"{veiculo.get('make', veiculo.get('name', 'Veículo'))} "
            f"{veiculo.get('model', '')} | R$ {veiculo['price']:.2f}"
        ): veiculo
        for veiculo in veiculos
    }
    ctk.CTkLabel(
        janela,
        text="Veículo disponível",
        font=("Arial", 14),
        text_color="#FFFFFF"
    ).pack(pady=(7, 2))
    seletor_veiculo = ctk.CTkComboBox(
        janela,
        width=350,
        values=list(opcoes_veiculos)
    )
    seletor_veiculo.pack()
    seletor_veiculo.set(next(iter(opcoes_veiculos)))

    ctk.CTkLabel(
        janela,
        text="Valor pago (R$)",
        font=("Arial", 14),
        text_color="#FFFFFF"
    ).pack(pady=(7, 2))
    campo_valor = ctk.CTkEntry(
        janela,
        width=350,
        height=38,
        placeholder_text="Valor do veículo"
    )
    campo_valor.pack()

    def atualizar_valor(escolha):
        veiculo = opcoes_veiculos[escolha]
        campo_valor.delete(0, "end")
        campo_valor.insert(0, str(veiculo["price"]))

    seletor_veiculo.configure(command=atualizar_valor)
    atualizar_valor(seletor_veiculo.get())

    def registrar():
        valores = {
            chave: campo.get().strip()
            for chave, campo in campos.items()
        }
        if not all(valores.values()) or not campo_valor.get().strip():
            messagebox.showwarning(
                "Atenção",
                "Preencha todos os campos obrigatórios."
            )
            return

        try:
            valor = parse_valor(campo_valor.get())
        except ValueError:
            messagebox.showerror("Erro", "Informe um valor válido.")
            return

        veiculo = opcoes_veiculos[seletor_veiculo.get()]
        dados = {
            **valores,
            "placa": veiculo["car_plate"],
            "valor": valor
        }

        try:
            resposta = requests.post(
                f"{BUY_API_URL}/purchase",
                json=dados,
                timeout=10
            )
            resposta.raise_for_status()
            resultado = resposta.json()
            compra = resultado["compra"]
            messagebox.showinfo(
                "Sucesso",
                f"{resultado['mensagem']}\nID da compra: {compra['purchase_id']}"
            )
            janela.destroy()

        except requests.exceptions.HTTPError:
            try:
                mensagem = resposta.json().get(
                    "detail",
                    "Não foi possível registrar a compra."
                )
            except ValueError:
                mensagem = "Erro ao processar a resposta da API."
            messagebox.showerror("Erro", mensagem)

        except requests.exceptions.RequestException as erro:
            print("Erro de conexão:", erro)
            messagebox.showerror(
                "Erro",
                "Não foi possível conectar à API de compra na porta 8002."
            )

    ctk.CTkButton(
        janela,
        text="REGISTRAR COMPRA",
        width=350,
        height=45,
        fg_color="#C62828",
        hover_color="#8E0000",
        font=("Arial", 15, "bold"),
        command=registrar
    ).pack(pady=22)


def consultar_compra():
    janela = ctk.CTkToplevel(app)
    janela.title("Katchau - Consultar Compra")
    janela.geometry("650x520")
    janela.configure(fg_color="#1E1E1E")
    janela.grab_set()

    ctk.CTkLabel(
        janela,
        text="CONSULTAR COMPRA",
        font=("Arial", 24, "bold"),
        text_color="#FFFFFF"
    ).pack(pady=20)
    campo_id = ctk.CTkEntry(
        janela,
        width=300,
        height=38,
        placeholder_text="ID da compra"
    )
    campo_id.pack(pady=5)

    texto = ctk.CTkTextbox(janela, width=590, height=330, font=("Arial", 14))
    texto.pack(padx=20, pady=15)
    texto.configure(state="disabled")

    def buscar():
        try:
            purchase_id = int(campo_id.get().strip())
        except ValueError:
            messagebox.showwarning("Atenção", "Informe um ID numérico.")
            return

        try:
            resposta = requests.get(
                f"{BUY_API_URL}/purchase/{purchase_id}",
                timeout=10
            )
            resposta.raise_for_status()
            compra = resposta.json()
            cliente = compra["client"]
            veiculo = compra["car"]
            vendedor = compra["vendedor"]
            detalhes = (
                f"Compra: {compra['purchase_id']}\n"
                f"Cliente: {cliente['name']} ({cliente['email']})\n"
                f"Veículo: {veiculo['make']} {veiculo['model']} "
                f"({veiculo['year']})\n"
                f"Placa: {veiculo['license_plate']}\n"
                f"Valor: R$ {compra['price']:.2f}\n"
                f"Vendedor: {vendedor['name']}\n"
                f"Data: {compra['buy_date']}\n"
                f"Desconto: {compra['discount']}"
            )
            texto.configure(state="normal")
            texto.delete("1.0", "end")
            texto.insert("end", detalhes)
            texto.configure(state="disabled")

        except requests.exceptions.HTTPError:
            try:
                mensagem = resposta.json().get(
                    "detail",
                    "Não foi possível consultar a compra."
                )
            except ValueError:
                mensagem = "Erro ao processar a resposta da API."
            messagebox.showerror("Erro", mensagem)

        except requests.exceptions.RequestException as erro:
            print("Erro de conexão:", erro)
            messagebox.showerror(
                "Erro",
                "Não foi possível conectar à API de compra na porta 8002."
            )

    ctk.CTkButton(
        janela,
        text="CONSULTAR",
        width=300,
        height=42,
        fg_color="#C62828",
        hover_color="#8E0000",
        command=buscar
    ).pack(pady=5)


# JANELA PRINCIPAL

app = ctk.CTk()

app.title("Katchau - Compra e Venda")
app.geometry("1000x620")
app.configure(fg_color="#1E1E1E")

# MENU LATERAL

menu = ctk.CTkFrame(
    app,
    width=220,
    fg_color="#151515",
    corner_radius=0
)
menu.pack(side="left", fill="y")

logo = ctk.CTkLabel(
    menu,
    text="KATCHAU",
    font=("Arial", 28, "bold"),
    text_color="#C62828"
)
logo.pack(pady=30)

opcoes = [
    "Início",
    "Clientes",
    "Vendedores",
    "API de Veículos",
    "Aluguel",
    "Compra de Veículos",
    "Consultar Compra",
    "Venda de Veículos",
    "Comissões",
    "Histórico"
]

for opcao in opcoes:

    if opcao == "Venda de Veículos":
        comando = abrir_venda

    elif opcao == "API de Veículos":
        comando = abrir_cadastro_veiculo

    elif opcao == "Compra de Veículos":
        comando = abrir_compra

    elif opcao == "Consultar Compra":
        comando = consultar_compra

    elif opcao == "Histórico":
        comando = consultar_historico

    else:
        comando = lambda nome=opcao: messagebox.showinfo(
            "Katchau",
            f"A seção {nome} ainda não foi implementada."
        )

    botao_menu = ctk.CTkButton(
        menu,
        text=opcao,
        width=190,
        height=40,
        fg_color="transparent",
        hover_color="#333333",
        text_color="#FFFFFF",
        anchor="w",
        command=comando
    )
    botao_menu.pack(pady=5, padx=10)


# ÁREA PRINCIPAL

conteudo = ctk.CTkFrame(
    app,
    fg_color="#1E1E1E"
)
conteudo.pack(
    side="right",
    expand=True,
    fill="both",
    padx=30,
    pady=30
)

titulo = ctk.CTkLabel(
    conteudo,
    text="COMPRA E VENDA DE VEÍCULOS",
    font=("Arial", 28, "bold"),
    text_color="#FFFFFF"
)
titulo.pack(pady=40)

subtitulo = ctk.CTkLabel(
    conteudo,
    text="Consulte as APIs de veículos e gerencie compras e vendas pelo sistema Katchau.",
    font=("Arial", 15),
    text_color="#BBBBBB"
)
subtitulo.pack(pady=10)

card = ctk.CTkFrame(
    conteudo,
    width=400,
    height=340,
    fg_color="#292929",
    corner_radius=15
)
card.pack(pady=35)
card.pack_propagate(False)

titulo_card = ctk.CTkLabel(
    card,
    text="APIs DE VEÍCULOS E VENDAS",
    font=("Arial", 21, "bold"),
    text_color="#FFFFFF"
)
titulo_card.pack(pady=35)

botao_cadastro = ctk.CTkButton(
    card,
    text="CADASTRAR VEÍCULO",
    width=250,
    height=42,
    fg_color="#444444",
    hover_color="#333333",
    font=("Arial", 14, "bold"),
    command=abrir_cadastro_veiculo
)
botao_cadastro.pack(pady=6)

botao_compra = ctk.CTkButton(
    card,
    text="COMPRAR VEÍCULO",
    width=250,
    height=42,
    fg_color="#C62828",
    hover_color="#8E0000",
    font=("Arial", 14, "bold"),
    command=abrir_compra
)
botao_compra.pack(pady=6)

botao_venda = ctk.CTkButton(
    card,
    text="REGISTRAR VENDA",
    width=250,
    height=42,
    fg_color="#C62828",
    hover_color="#8E0000",
    font=("Arial", 14, "bold"),
    command=abrir_venda
)
botao_venda.pack(pady=6)


app.mainloop()

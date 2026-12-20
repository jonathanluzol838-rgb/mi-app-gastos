
from flask import Flask, request, redirect

app = Flask(__name__)
usuarios = {}

@app.route("/")
def inicio():
    html = "<h1>Control de Gastos</h1>"
    html += """
    <h2>Crea tu cuenta</h2>
    <form method="POST" action="/crear">
        Tu nombre: <input name="nombre" required><br><br>
        ¿Cuánto dinero tienes?: <input name="balance" type="number" required><br><br>
        <button>Crear mi cuenta</button>
    </form>
    <h2>¿Ya tienes cuenta? Entra aquí:</h2>
    """
    for nombre in usuarios:
        html += f'<a href="/{nombre}"><button style="font-size:20px;padding:10px 20px">{nombre}</button></a><br><br>'
    return html

@app.route("/crear", methods=["POST"])
def crear():
    nombre = request.form["nombre"]
    balance = float(request.form["balance"])
    usuarios[nombre] = {"balance": balance, "gastos": []}
    return redirect(f"/{nombre}")

@app.route("/<usuario>")
def ver(usuario):
    if usuario not in usuarios:
        return "Esa cuenta no existe"
    datos = usuarios[usuario]
    html = f"<h1>Hola {usuario}</h1>"
    html += f"<h2>Balance: ${datos['balance']:.2f}</h2>"
    html += f"""
    <form method="POST" action="/agregar/{usuario}">
        Nombre: <input name="nombre" required><br><br>
        Monto: <input name="monto" type="number" required><br><br>
        <button>Agregar gasto</button>
    </form>
    <h3>Tus gastos:</h3>
    """
    for g in datos["gastos"]:
        html += f"- {g['nombre']}: ${g['monto']}<br>"
    html += '<br><a href="/">Salir / Cambiar de cuenta</a>'
    return html

@app.route("/agregar/<usuario>", methods=["POST"])
def agregar(usuario):
    nombre = request.form["nombre"]
    monto = float(request.form["monto"])
    usuarios[usuario]["balance"] -= monto
    usuarios[usuario]["gastos"].append({"nombre": nombre, "monto": monto})
    return redirect(f"/{usuario}")

import os
port = int(os.environ.get("PORT", 5000))
app.run(host="0.0.0.0", port=port)
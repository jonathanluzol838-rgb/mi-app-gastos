
from flask import Flask, request, redirect, session

app = Flask(__name__)
app.secret_key = "mi-clave-secreta-1234"

usuarios = {}

ESTILO = """
<style>
    * { box-sizing: border-box; font-family: Arial, sans-serif; }
  body {
    margin:0; min-height:100vh;
    background: linear-gradient(-45deg, #667eea, #764ba2, #f093fb, #4facfe);
    background-size: 400% 400%;
    animation: fondo 12s ease infinite;
    display:flex; justify-content:center; padding:30px 15px;
  }
  @keyframes fondo {
    0%{background-position:0% 50%} 50%{background-position:100% 50%} 100%{background-position:0% 50%}
  }
  .card {
    background:white; width:100%; max-width:450px; height:fit-content;
    padding:28px; border-radius:22px;
    box-shadow:0 20px 40px rgba(0,0,0,.25);
    animation: entrar .7s ease;
  }
  @keyframes entrar {
    from{opacity:0; transform:translateY(25px) scale(.97)}
    to{opacity:1; transform:translateY(0) scale(1)}
  }
  h1 { text-align:center; margin:0 0 8px; animation: flotar 3s ease-in-out infinite; }
  @keyframes flotar { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-5px)} }
  h2,h3 { color:#333; }
  input {
    width:100%; padding:12px; margin:6px 0 14px;
    border:2px solid #e5e7eb; border-radius:12px; font-size:16px;
    transition:.25s;
  }
  input:focus { outline:none; border-color:#764ba2; transform:scale(1.02); }
  button {
    width:100%; padding:13px; border:none; border-radius:12px;
    background:linear-gradient(135deg,#667eea,#764ba2);
    color:white; font-size:16px; font-weight:bold; cursor:pointer;
    transition:.25s;
  }
  button:hover { transform:translateY(-2px) scale(1.02); box-shadow:0 10px 20px rgba(0,0,0,.2); }
  button:active { transform:scale(.98); }
  .gasto {
    background:#f3f4f6; padding:12px 15px; border-radius:12px; margin:8px 0;
    animation: entrar .5s ease;
  }
  .balance {
    background:linear-gradient(135deg,#667eea,#764ba2); color:white;
    text-align:center; padding:16px; border-radius:16px; font-size:20px;
  }
</style>
"""

@app.route("/")
def inicio():
    error = request.args.get("error", "")
    html = ESTILO + "<div class='card'><h1>💸 Control de Gastos</h1>"
    if error:
        html += f"<p style='color:red;text-align:center'>{error}</p>"
    html += """
    <h2>✨ Crea tu cuenta</h2>
    <form method="POST" action="/crear">
    Tu nombre: <input name="nombre" required>
    Tu clave: <input name="password" type="password" required>
    ¿Cuánto dinero tienes?: <input name="balance" type="number" step="0.01" required>
    <button>Crear mi cuenta 🚀</button>
    </form>
    <h2>👋 ¿Ya tienes cuenta?</h2>
    <form method="POST" action="/entrar">
    Tu nombre: <input name="nombre" required>
    Tu clave: <input name="password" type="password" required>
    <button>Entrar 🔑</button>
    </form></div>
    """
    return html

@app.route("/crear", methods=["POST"])
def crear():
    nombre = request.form["nombre"].strip()
    password = request.form["password"]
    balance = float(request.form["balance"])
    if nombre in usuarios:
        return redirect("/?error=Ese nombre ya existe")
    usuarios[nombre] = {"password": password, "balance": balance, "gastos": []}
    session["usuario"] = nombre
    return redirect(f"/{nombre}")

@app.route("/entrar", methods=["POST"])
def entrar():
    nombre = request.form["nombre"].strip()
    password = request.form["password"]
    if nombre not in usuarios:
        return redirect("/?error=Esa cuenta no existe")
    if usuarios[nombre]["password"] != password:
        return redirect("/?error=Clave incorrecta")
    session["usuario"] = nombre
    return redirect(f"/{nombre}")

@app.route("/salir")
def salir():
    session.clear()
    return redirect("/")

@app.route("/<usuario>")
def ver(usuario):
    if session.get("usuario") != usuario:
        return redirect("/?error=Entra con tu cuenta primero")
    datos = usuarios[usuario]
    html = ESTILO + f"<div class='card'><h1>👋 Hola, {usuario}</h1>"
    html += f"<div class='balance'>💰 Te quedan: ${datos['balance']:.2f}</div>"
    html += f"""
    <h3>➕ Agregar gasto</h3>
    <form method="POST" action="/agregar/{usuario}">
        Nombre: <input name="nombre" required>
        Monto: <input name="monto" type="number" step="0.01" required>
        <button>Agregar gasto ✨</button>
    </form>
    <h3>🧾 Tus gastos:</h3>
    """
    for g in datos["gastos"]:
        html += f"<div class='gasto'>{g['nombre']} - <b>${g['monto']:.2f}</b></div>"
    html += '<br><a href="/salir"><button>Cerrar sesión 🚪</button></a></div>'
    return html

@app.route("/agregar/<usuario>", methods=["POST"])
def agregar(usuario):
    if session.get("usuario") != usuario:
        return redirect("/?error=Entra con tu cuenta primero")
    nombre = request.form["nombre"]
    monto = float(request.form["monto"])
    usuarios[usuario]["balance"] -= monto
    usuarios[usuario]["gastos"].append({"nombre": nombre, "monto": monto})
    return redirect(f"/{usuario}")
from flask import jsonify, Response

@app.after_request
def add_pwa(resp):
    if resp.mimetype == "text/html" and resp.status_code == 200:
        try:
            body = resp.get_data(as_text=True)
            if "manifest.json" not in body:
                body = body.replace("</head>", '<link rel="manifest" href="/manifest.json"><meta name="theme-color" content="#7c3aed"><script>if("serviceWorker" in navigator)navigator.serviceWorker.register("/sw.js")</script></head>')
                resp.set_data(body)
        except:
            pass
    return resp

@app.route("/manifest.json")
def manifest():
    return jsonify({"name":"Mis Gastos","short_name":"Gastos","start_url":"/jonathan","display":"standalone","background_color":"#7c3aed","theme_color":"#7c3aed","icons":[{"src":"/icon.png","sizes":"512x512","type":"image/png","purpose":"any"}]})

@app.route("/sw.js")
def sw():
    return Response("self.addEventListener('fetch',function(e){})", mimetype="application/javascript")

@app.route("/icon.svg")
def icon():
    return Response('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" rx="100" fill="#7c3aed"/><text x="50%" y="55%" font-size="220" text-anchor="middle" fill="white" font-family="Arial" font-weight="bold">$</text></svg>', mimetype="image/svg+xml")
   import zlib, struct
@app.route("/icon.png")
def icon_png():
    w=h=512
    raw=b''.join(b'\x00'+bytes([124,58,237,255])*w for _ in range(h))
    def chunk(t,d):
        c=struct.pack('>I',len(d))+t+d
        return c+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b'')
    return Response(png,mimetype="image/png")
if __name__ == "__main__":
    app.run(debug=True)

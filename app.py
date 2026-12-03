
from flask import Flask, redirect
from datetime import datetime

app = Flask(__name__)

# Etat des deux prises
prise1 = False
prise2 = False


# Page d'accueil
@app.route("/")
def accueil():

    html = """
    <h1>Mes prises connectees</h1>

    <h2>Prise 1</h2>
    <p>Etat : PRISE1</p>

    <form action="/prise1/on" method="POST">
        <button>Allumer</button>
    </form>

    <form action="/prise1/off" method="POST">
        <button>Eteindre</button>
    </form>

    <h2>Prise 2</h2>
    <p>Etat : PRISE2</p>

    <form action="/prise2/on" method="POST">
        <button>Allumer</button>
    </form>

    <form action="/prise2/off" method="POST">
        <button>Eteindre</button>
    </form>
    """

    html = html.replace("PRISE1", str(prise1))
    html = html.replace("PRISE2", str(prise2))

    return html


# Allumer la prise 1
@app.route("/prise1/on", methods=["POST"])
def allumer1():

    global prise1
    prise1 = True

    return redirect("/")


# Eteindre la prise 1
@app.route("/prise1/off", methods=["POST"])
def eteindre1():

    global prise1
    prise1 = False

    return redirect("/")


# Allumer la prise 2
@app.route("/prise2/on", methods=["POST"])
def allumer2():

    global prise2
    prise2 = True

    return redirect("/")


# Eteindre la prise 2
@app.route("/prise2/off", methods=["POST"])
def eteindre2():

    global prise2
    prise2 = False

    return redirect("/")


# Demarrer le serveur
app.run(host="0.0.0.0", port=5000)

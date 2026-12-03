

from flask import Flask, redirect
import requests

app = Flask(__name__)

# Adresse IP de l'ESP8266
ESP_IP = "http://172.20.10.5"

# Etat des deux prises
prise1 = False
prise2 = False


# Recuperer l'etat reel de la prise 1
def actualiser_prise1():

    global prise1

    try:
        reponse = requests.get(ESP_IP + "/status", timeout=3)

        reponse.raise_for_status()

        donnees = reponse.json()

        prise1 = donnees["state"]

        return True

    except requests.RequestException:
        return False


# Page d'accueil
@app.route("/")
def accueil():

    # Recuperer l'etat de l'ESP8266
    connexion = actualiser_prise1()

    html = """
    <html>
    <head>
        <meta charset="UTF-8">
        <meta http-equiv="refresh" content="2">
        <title>Mes prises connectees</title>
    </head>

    <body>

    <h1>Mes prises connectees</h1>

    <h2>Prise 1</h2>

    <p>Etat : PRISE1</p>

    <p>Connexion ESP8266 : CONNEXION</p>

    <form action="/prise1/on" method="POST">
        <button>Allumer</button>
    </form>

    <form action="/prise1/off" method="POST">
        <button>Eteindre</button>
    </form>

    <hr>

    <h2>Prise 2</h2>

    <p>Etat : PRISE2</p>

    <form action="/prise2/on" method="POST">
        <button>Allumer</button>
    </form>

    <form action="/prise2/off" method="POST">
        <button>Eteindre</button>
    </form>

    </body>
    </html>
    """

    html = html.replace("PRISE1", "ALLUMEE" if prise1 else "ETEINTE")

    html = html.replace("PRISE2", "ALLUMEE" if prise2 else "ETEINTE")

    html = html.replace(
        "CONNEXION",
        "Connecte" if connexion else "Non connecte"
    )

    return html


# Allumer la prise 1
@app.route("/prise1/on", methods=["POST"])
def allumer1():

    global prise1

    try:
        reponse = requests.get(ESP_IP + "/on", timeout=3)
        reponse.raise_for_status()

        prise1 = reponse.json()["state"]

    except requests.RequestException:
        return "Erreur : ESP8266 non disponible", 503

    return redirect("/")


# Eteindre la prise 1
@app.route("/prise1/off", methods=["POST"])
def eteindre1():

    global prise1

    try:
        reponse = requests.get(ESP_IP + "/off", timeout=3)
        reponse.raise_for_status()

        prise1 = reponse.json()["state"]

    except requests.RequestException:
        return "Erreur : ESP8266 non disponible", 503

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
if __name__ == "__main__":

    app.run(host="0.0.0.0", port=5000)

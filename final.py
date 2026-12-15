
from flask import Flask, redirect, request, session
from flask_cors import CORS
from functools import wraps
import paho.mqtt.client as mqtt
import schedule
import time
import threading

# Création de l'application Flask
app = Flask(__name__)
CORS(app)

# Configuration de la connexion
app.secret_key = "d40d33352fb819bdd7fbc3015866a292532b767f6ec3e90d30503b55c0a7c610"

UTILISATEUR = "Cloclo"
MOT_DE_PASSE = "TDB"

# Adresse du broker MQTT
MQTT_SERVER = "172.20.10.2"
MQTT_PORT = 1883

# Topics MQTT de la prise 1
topicCommande1 = "sae/prise1/commande"
topicEtat1 = "sae/prise1/etat"

# Topics MQTT de la prise 2
topicCommande2 = "sae/prise2/commande"
topicEtat2 = "sae/prise2/etat"

# Etat des deux prises
prise1 = False
prise2 = False


# Reception des messages MQTT
def recevoir_message(client, userdata, message):
    global prise1, prise2

    etat = message.payload.decode()

    if message.topic == topicEtat1:
        if etat == "ON":
            prise1 = True
        elif etat == "OFF":
            prise1 = False

        print("Etat de la prise 1 :", etat)

    elif message.topic == topicEtat2:
        if etat == "ON":
            prise2 = True
        elif etat == "OFF":
            prise2 = False

        print("Etat de la prise 2 :", etat)


# Creation du client MQTT
client = mqtt.Client(client_id="RaspberryPi-Prises")
client.on_message = recevoir_message

client.connect(MQTT_SERVER, MQTT_PORT, 60)

client.subscribe(topicEtat1)
client.subscribe(topicEtat2)

client.loop_start()


# Commander la prise 1
def commander_prise1(commande):
    client.publish(topicCommande1, commande)


# Commander la prise 2
def commander_prise2(commande):
    client.publish(topicCommande2, commande)


# Commander toutes les prises
def commander_toutes_les_prises(commande):
    commander_prise1(commande)
    commander_prise2(commande)


# Protection des pages
def connexion_obligatoire(f):

    @wraps(f)
    def verifier_connexion(*args, **kwargs):

        if not session.get("connecte"):
            return redirect("/login")

        return f(*args, **kwargs)

    return verifier_connexion


# Page de connexion
@app.route("/login", methods=["GET", "POST"])
def login():

    erreur = ""

    if request.method == "POST":

        utilisateur = request.form.get("utilisateur")
        mot_de_passe = request.form.get("mot_de_passe")

        if utilisateur == UTILISATEUR and mot_de_passe == MOT_DE_PASSE:
            session["connecte"] = True
            return redirect("/")

        else:
            erreur = "Identifiant ou mot de passe incorrect"

    html = """
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Connexion</title>

        <style>
            body {
                font-family: Arial, sans-serif;
                background-color: #FCEEF2;
                color: #66545C;
                text-align: center;
                margin: 30px;
            }

            h1 {
                color: #B87991;
            }

            input {
                padding: 8px;
                border: 1px solid #E5C5D2;
                border-radius: 8px;
                background-color: #FFF9FB;
            }

            button {
                border: none;
                border-radius: 12px;
                padding: 11px 20px;
                background-color: #E8D8EE;
                color: #66545C;
                cursor: pointer;
            }
        </style>
    </head>

    <body>
        <h1>Connexion à Galactique</h1>

        <form method="POST">
            <p>Identifiant :</p>
            <input type="text" name="utilisateur" required>

            <p>Mot de passe :</p>
            <input type="password" name="mot_de_passe" required>

            <br><br>
            <button type="submit">Se connecter</button>
        </form>

        <p>ERREUR</p>
    </body>
    </html>
    """

    html = html.replace("ERREUR", erreur)

    return html


# Deconnexion
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


# Page d'accueil
@app.route("/")
@connexion_obligatoire
def accueil():

    html = """
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Mes prises connectees</title>

        <style>
            body {
                font-family: Arial, sans-serif;
                background-color: #FCEEF2;
                color: #66545C;
                text-align: center;
                margin: 30px;
            }

            h1 {
                color: #B87991;
            }

            h2 {
                color: #C58AA1;
                margin-top: 25px;
            }

            h3 {
                color: #B98299;
            }

            button {
                border: none;
                border-radius: 12px;
                padding: 11px 20px;
                margin: 5px;
                font-size: 15px;
                cursor: pointer;
                color: #66545C;
                background-color: #E8D8EE;
                transition: 0.2s;
            }

            button:hover {
                opacity: 0.75;
            }

            form {
                margin: 8px;
            }

            input {
                padding: 8px;
                border: 1px solid #E5C5D2;
                border-radius: 8px;
                background-color: #FFF9FB;
                color: #66545C;
            }

            .allumer {
                background-color: #C5E8CC;
                color: #426B4A;
            }

            .eteindre {
                background-color: #F2C6C6;
                color: #914F4F;
            }

            hr {
                border: none;
                border-top: 1px solid #E8CDD8;
                margin: 25px 0;
            }
        </style>
    </head>

    <body>

    <h1>Mes prises connectees</h1>

    <a href="/logout">
        <button>Se déconnecter</button>
    </a>

    <hr>

    <h2>Prise 1</h2>
    <p>Etat : PRISE1</p>

    <form action="/prise1/on" method="POST">
        <button class="allumer">Allumer</button>
    </form>

    <form action="/prise1/off" method="POST">
        <button class="eteindre">Eteindre</button>
    </form>

    <hr>

    <h2>Prise 2</h2>
    <p>Etat : PRISE2</p>

    <form action="/prise2/on" method="POST">
        <button class="allumer">Allumer</button>
    </form>

    <form action="/prise2/off" method="POST">
        <button class="eteindre">Eteindre</button>
    </form>

    <hr>

    <h2>Programmation quotidienne</h2>

    <form action="/horaires" method="POST">

        <h3>Prise 1</h3>

        <label>Heure d'allumage :</label>
        <input type="time" name="allumage1"
               value="ALLUMAGE1" required>

        <label>Heure d'extinction :</label>
        <input type="time" name="extinction1"
               value="EXTINCTION1" required>

        <h3>Prise 2</h3>

        <label>Heure d'allumage :</label>
        <input type="time" name="allumage2"
               value="ALLUMAGE2" required>

        <label>Heure d'extinction :</label>
        <input type="time" name="extinction2"
               value="EXTINCTION2" required>

        <br><br>

        <button type="submit">Enregistrer les horaires</button>

    </form>

    <hr>

    <h2>Commande générale</h2>

    <form action="/toutes/on" method="POST">
        <button class="allumer" type="submit">
            ALLUMER TOUTES LES LEDs
        </button>
    </form>

    <form action="/toutes/off" method="POST">
        <button class="eteindre" type="submit">
            ETEINDRE TOUTES LES LEDs
        </button>
    </form>

    </body>
    </html>
    """

    html = html.replace("PRISE1", "ALLUMEE" if prise1 else "ETEINTE")
    html = html.replace("PRISE2", "ALLUMEE" if prise2 else "ETEINTE")

    html = html.replace("ALLUMAGE1", horaires["prise1"]["allumage"])
    html = html.replace("EXTINCTION1", horaires["prise1"]["extinction"])
    html = html.replace("ALLUMAGE2", horaires["prise2"]["allumage"])
    html = html.replace("EXTINCTION2", horaires["prise2"]["extinction"])

    return html


# Routes des prises individuelles

@app.route("/prise1/on", methods=["POST"])
@connexion_obligatoire
def allumer1():
    commander_prise1("ON")
    return redirect("/")


@app.route("/prise1/off", methods=["POST"])
@connexion_obligatoire
def eteindre1():
    commander_prise1("OFF")
    return redirect("/")


@app.route("/prise2/on", methods=["POST"])
@connexion_obligatoire
def allumer2():
    commander_prise2("ON")
    return redirect("/")


@app.route("/prise2/off", methods=["POST"])
@connexion_obligatoire
def eteindre2():
    commander_prise2("OFF")
    return redirect("/")


# Routes de la commande generale

@app.route("/toutes/on", methods=["POST"])
@connexion_obligatoire
def allumer_toutes():
    commander_toutes_les_prises("ON")
    return redirect("/")


@app.route("/toutes/off", methods=["POST"])
@connexion_obligatoire
def eteindre_toutes():
    commander_toutes_les_prises("OFF")
    return redirect("/")

@app.route("/etats", methods=["GET"])
@connexion_obligatoire
def obtenir_etats():
    return {
        "prise1": prise1,
        "prise2": prise2
    }


# Fonctions d'allumage automatique

def allumage_auto1():
    commander_prise1("ON")
    print("Allumage automatique de la prise 1")


def extinction_auto1():
    commander_prise1("OFF")
    print("Extinction automatique de la prise 1")


def allumage_auto2():
    commander_prise2("ON")
    print("Allumage automatique de la prise 2")


def extinction_auto2():
    commander_prise2("OFF")
    print("Extinction automatique de la prise 2")


# Horaires programmables
horaires = {
    "prise1": {"allumage": "08:00", "extinction": "10:00"},
    "prise2": {"allumage": "18:00", "extinction": "22:00"}
}


# Mise a jour de la programmation
def mettre_a_jour_programmation():

    schedule.clear()

    schedule.every().day.at(
        horaires["prise1"]["allumage"]
    ).do(allumage_auto1)

    schedule.every().day.at(
        horaires["prise1"]["extinction"]
    ).do(extinction_auto1)

    schedule.every().day.at(
        horaires["prise2"]["allumage"]
    ).do(allumage_auto2)

    schedule.every().day.at(
        horaires["prise2"]["extinction"]
    ).do(extinction_auto2)


# Modifier les horaires depuis le site
@app.route("/horaires", methods=["POST"])
@connexion_obligatoire
def modifier_horaires():

    global horaires

    allumage1 = request.form.get("allumage1")
    extinction1 = request.form.get("extinction1")
    allumage2 = request.form.get("allumage2")
    extinction2 = request.form.get("extinction2")

    try:
        for heure in [allumage1, extinction1, allumage2, extinction2]:
            time.strptime(heure, "%H:%M")

        if extinction1 <= allumage1:
            return "L'extinction de la prise 1 doit être après l'allumage", 400

        if extinction2 <= allumage2:
            return "L'extinction de la prise 2 doit être après l'allumage", 400
        horaires["prise1"]["allumage"] = allumage1
        horaires["prise1"]["extinction"] = extinction1
        horaires["prise2"]["allumage"] = allumage2
        horaires["prise2"]["extinction"] = extinction2

        mettre_a_jour_programmation()

        print("Nouveaux horaires enregistres !")

        return redirect("/")

    except (ValueError, TypeError):
        return "Horaires invalides", 400


# Verifier les horaires
def verifier_horaires():

    while True:
        schedule.run_pending()
        time.sleep(1)


# Demarrer le serveur HTTPS
if __name__ == "__main__":

    mettre_a_jour_programmation()

    thread = threading.Thread(target=verifier_horaires)
    thread.daemon = True
    thread.start()

    app.run(
        host="0.0.0.0",
        port=5001,
        debug=False,
        ssl_context=(
            "/home/modia/certificats/certificat.crt",
            "/home/modia/certificats/cle_privee.key"
        )
    )

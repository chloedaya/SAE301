from flask import Flask, redirect, request, session
from functools import wraps
import paho.mqtt.client as mqtt
import schedule
import time
import threading

app = Flask(__name__)

# Identifiants de connexion
app.secret_key = "53f4427377904471f3add5989f6a45192bdf66da6b9f1f6b7dc1bc058a6ddf79"

UTILISATEUR = "Cloclo"
MOT_DE_PASSE = "Naoetende2"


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


# Fonction executee quand un message MQTT est recu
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

# Associer la fonction de reception des messages
client.on_message = recevoir_message


# Connexion au broker MQTT
client.connect(MQTT_SERVER, MQTT_PORT, 60)

# Ecouter les messages MQTT
client.subscribe(topicEtat1)
client.subscribe(topicEtat2)
client.loop_start()


# Envoyer une commande a la prise 1
def commander_prise1(commande):
    client.publish(topicCommande1, commande)


# Envoyer une commande a la prise 2
def commander_prise2(commande):
    client.publish(topicCommande2, commande)


# Fonction pour proteger les pages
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
    </head>

    <body>

    <h1>Connexion</h1>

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

# Deconnexion de l'utilisateur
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
        <meta http-equiv="refresh" content="2">
        <title>Mes prises connectees</title>
    </head>

    <body>

    <h1>Mes prises connectees</h1>
    
    <a href="/logout">
    <button>Se déconnecter</button>
    </a>

    <h2>Prise 1</h2>
    <p>Etat : PRISE1</p>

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

    return html


# Allumer la prise 1
@app.route("/prise1/on", methods=["POST"])
@connexion_obligatoire
def allumer1():

    commander_prise1("ON")

    return redirect("/")


# Eteindre la prise 1
@app.route("/prise1/off", methods=["POST"])
@connexion_obligatoire
def eteindre1():

    commander_prise1("OFF")

    return redirect("/")


# Allumer la prise 2
@app.route("/prise2/on", methods=["POST"])
@connexion_obligatoire
def allumer2():

    commander_prise2("ON")

    return redirect("/")


# Eteindre la prise 2
@app.route("/prise2/off", methods=["POST"])
@connexion_obligatoire
def eteindre2():

    commander_prise2("OFF")

    return redirect("/")


# Allumer prise 1
def allumage_auto1():

    commander_prise1("ON")
    print("Allumage automatique de la prise 1")


# Eteindre prise 1
def extinction_auto1():

    commander_prise1("OFF")
    print("Extinction automatique de la prise 1")


# Allumer prise 2
def allumage_auto2():

    commander_prise2("ON")
    print("Allumage automatique de la prise 2")


# Eteindre prise 2
def extinction_auto2():

    commander_prise2("OFF")
    print("Extinction automatique de la prise 2")


# Horaires prise 1
schedule.every().day.at("15:16").do(allumage_auto1)
schedule.every().day.at("15:17").do(extinction_auto1)

schedule.every().day.at("18:00").do(allumage_auto1)
schedule.every().day.at("22:00").do(extinction_auto1)


# Horaires prise 2
schedule.every().day.at("16:50").do(allumage_auto2)
schedule.every().day.at("16:51").do(extinction_auto2)

schedule.every().day.at("19:00").do(allumage_auto2)
schedule.every().day.at("23:00").do(extinction_auto2)


# Verifier les horaires
def verifier_horaires():

    while True:
        schedule.run_pending()
        time.sleep(1)


# Demarrer le serveur
if __name__ == "__main__":

    thread = threading.Thread(target=verifier_horaires)
    thread.daemon = True
    thread.start()

    app.run(
        host="0.0.0.0",
        port=5000,
        ssl_context=(
            "/home/modia/certificats/certificat.crt",
            "/home/modia/certificats/cle_privee.key"
        )
    )


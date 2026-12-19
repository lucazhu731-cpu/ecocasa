import os
import re
import smtplib
import sqlite3
import ssl
from datetime import date, datetime
from email.message import EmailMessage
from functools import wraps
from urllib.parse import quote

from flask import (Flask, abort, flash, redirect, render_template,
                   render_template_string, request, session, url_for)

from itsdangerous import BadData, URLSafeTimedSerializer
from werkzeug.security import check_password_hash, generate_password_hash

from cf import calcola_cf, valida_cf, COMUNI
from I18n import EMAIL_BENVENUTO, EMAIL_RESET, traduci

app = Flask(__name__)
# Serve per ricordare chi ha fatto l'accesso (per un progetto vero usa una chiave segreta tua)
app.secret_key = os.environ.get("SECRET_KEY", "ecocasa-chiave-di-studio")

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ecocasa.db")

# L'amministratore è l'account registrato con questa email (impostata nel file WSGI / avvia.sh)
ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "").strip().lower()

NOMI_CASA = {1: "Casa piccola", 2: "Casa media", 3: "Casa grande"}
NOMI_LAMPADE = {3: "2-4 lampadine", 7: "4-6 lampadine", 10: "8+ lampadine", 1: "Eco-build"}
NOMI_DISPOSITIVI = {3: "3-5 dispositivi", 7: "6-8 dispositivi", 10: "10+ dispositivi", 1: "Eco-build"}


# ---------------------------------------------------------------- database
def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS utenti (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                cognome TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                cf TEXT NOT NULL,
                creato TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS calcoli (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                utente_id INTEGER NOT NULL,
                casa INTEGER, lampade INTEGER, dispositivi INTEGER,
                risultato REAL, data TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS contatti (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                utente_id INTEGER NOT NULL,
                testo TEXT NOT NULL,
                data TEXT NOT NULL
            );
        """)
        colonne = [r["name"] for r in conn.execute("PRAGMA table_info(utenti)")]
        if "password_hash" not in colonne:
            conn.execute("ALTER TABLE utenti ADD COLUMN password_hash TEXT")


def ora():
    return datetime.now().strftime("%d/%m/%Y %H:%M")


def utente_corrente():
    uid = session.get("utente_id")
    if not uid:
        return None
    with db() as conn:
        riga = conn.execute("SELECT * FROM utenti WHERE id = ?", (uid,)).fetchone()
    if riga is None:
        session.clear()
    return riga


def e_admin(utente):
    return bool(utente and ADMIN_EMAIL and utente["email"].lower() == ADMIN_EMAIL)


def richiede_accesso(funzione):
    """Se non hai fatto l'accesso, ti porta alla pagina di benvenuto."""
    @wraps(funzione)
    def avvolta(*args, **kwargs):
        if not utente_corrente():
            return redirect(url_for("benvenuto"))
        return funzione(*args, **kwargs)
    return avvolta


# ---------------------------------------------------------------- calcolo
def result_calculate(size, lights, device):
    home_coef = 100
    light_coef = 0.04
    devices_coef = 5
    return round(size * home_coef + lights * light_coef + device * devices_coef, 2)


# ---------------------------------------------------------------- email
def _invia(msg):
    utente = os.environ.get("GMAIL_USER")
    password = os.environ.get("GMAIL_APP_PASSWORD")
    if not utente or not password:
        return False
    msg["From"] = utente
    with smtplib.SMTP("smtp.gmail.com", 587, timeout=15) as server:
        server.starttls(context=ssl.create_default_context())
        server.login(utente, password)
        server.send_message(msg)
    return True


def lingua():
    l = request.cookies.get("lingua")
    return l if l in ("en", "zh") else "it"


def invia_benvenuto(nome, email):
    msg = EmailMessage()
    msg["To"] = email
    l = lingua()
    if l in EMAIL_BENVENUTO:
        oggetto, testo = EMAIL_BENVENUTO[l]
        msg["Subject"] = oggetto
        msg.set_content(testo.format(nome=nome))
    else:
        msg["Subject"] = "Benvenuto in EcoCasa!"
        msg.set_content(
            f"Ciao {nome},\n\n"
            "grazie per esserti registrato al calcolatore di efficienza energetica EcoCasa.\n"
            "Ora puoi scoprire quanto consuma la tua casa e come risparmiare.\n\n"
            "A presto!\nIl team EcoCasa"
        )
    return _invia(msg)


def invia_reset(nome, email, link):
    msg = EmailMessage()
    msg["To"] = email
    l = lingua()
    if l in EMAIL_RESET:
        oggetto, testo = EMAIL_RESET[l]
        msg["Subject"] = oggetto
        msg.set_content(testo.format(nome=nome, link=link))
    else:
        msg["Subject"] = "EcoCasa - reimposta la password"
        msg.set_content(
            f"Ciao {nome},\n\nclicca su questo link per scegliere una nuova password (vale 1 ora):\n{link}\n\n"
            "Se non l'hai chiesto tu, ignora questa email: non cambia niente.\nIl team EcoCasa")
    return _invia(msg)


def invia_contatto(utente, testo):
    """Manda a te (il Gmail configurato) il messaggio scritto dall'utente."""
    destinatario = os.environ.get("GMAIL_USER")
    if not destinatario:
        return False
    msg = EmailMessage()
    msg["Subject"] = f"EcoCasa - messaggio da {utente['nome']} {utente['cognome']}"
    msg["To"] = destinatario
    msg["Reply-To"] = utente["email"]
    msg.set_content(f"Da: {utente['nome']} {utente['cognome']} <{utente['email']}>\n\n{testo}")
    return _invia(msg)


# ---------------------------------------------------------------- pallino in alto a destra
PALLINO = """
<style>
  #cerchio-utente {
    position: fixed; top: 16px; right: 16px; z-index: 9999;
    width: 44px; height: 44px; border-radius: 50%;
    background: #2f7d3f; color: #fff; border: 3px solid #fff;
    display: flex; align-items: center; justify-content: center;
    font: 700 18px/1 sans-serif; text-decoration: none;
    box-shadow: 0 2px 8px rgba(0,0,0,.25);
  }
  #cerchio-utente:hover { background: #3e9b4f; }
  #indietro {
    position: fixed; top: 16px; left: 16px; z-index: 9999;
    padding: 10px 18px; border-radius: 999px;
    background: #2f7d3f; color: #fff; border: 3px solid #fff;
    font: 600 15px/1 sans-serif; text-decoration: none;
    box-shadow: 0 2px 8px rgba(0,0,0,.25);
  }
  #indietro:hover { background: #3e9b4f; }
</style>
{% if indietro_link %}<a id="indietro" href="{{ indietro_link }}">&larr; {{ indietro_testo }}</a>{% endif %}
<a id="cerchio-utente" href="{{ link }}" title="{{ titolo }}">{{ lettera }}</a>
"""


def passo_indietro():
    """Per le pagine del calcolatore (/1, /1/3, /1/3/10) dice dove tornare di un passo."""
    parti = [p for p in request.path.split("/") if p]
    if not 1 <= len(parti) <= 3 or not all(p.isdigit() for p in parti):
        return None, None
    testi = {1: "Cambia casa", 2: "Lampadine", 3: "Dispositivi"}
    link = "/" + "/".join(parti[:-1]) if len(parti) > 1 else "/"
    return link, testi[len(parti)]


BARRA = """
<style>
  #barra-opzioni {
    position: fixed; bottom: 16px; right: 16px; z-index: 9999;
    display: flex; gap: 8px; align-items: center;
  }
  #barra-opzioni a, #barra-opzioni button {
    min-width: 40px; height: 40px; padding: 0 12px; border-radius: 999px;
    background: #2f7d3f; color: #fff; border: 3px solid #fff; cursor: pointer;
    font: 700 14px/1 sans-serif; text-decoration: none;
    display: flex; align-items: center; justify-content: center;
    box-shadow: 0 2px 8px rgba(0,0,0,.25);
  }
  #barra-opzioni a.attiva { background: #fff; color: #2f7d3f; border-color: #2f7d3f; }
  /* modalità scura: inverte i colori della pagina e rimette a posto le immagini */
  html.scuro { filter: invert(1) hue-rotate(180deg); background: #fff; }
  html.scuro img, html.scuro video, html.scuro svg image { filter: invert(1) hue-rotate(180deg); }
</style>
<div id="barra-opzioni">
  <a href="/lingua/it?next={{ percorso }}" class="{{ 'attiva' if lang == 'it' }}">IT</a>
  <a href="/lingua/en?next={{ percorso }}" class="{{ 'attiva' if lang == 'en' }}">EN</a>
  <a href="/lingua/zh?next={{ percorso }}" class="{{ 'attiva' if lang == 'zh' }}">中文</a>
  <button type="button" id="tema-bottone" title="{{ {'en': 'Dark mode', 'zh': '深色模式'}.get(lang, 'Modalità scura') }}">&#9790;</button>
</div>
<script>
  document.getElementById('tema-bottone').addEventListener('click', function () {
    var scuro = document.documentElement.classList.toggle('scuro');
    try { localStorage.setItem('tema', scuro ? 'scuro' : 'chiaro'); } catch (e) {}
  });
</script>
"""

SCRIPT_TEMA = ("<script>try{if(localStorage.getItem('tema')==='scuro')"
               "document.documentElement.classList.add('scuro')}catch(e){}</script>")


@app.after_request
def aggiungi_pallino(risposta):
    # Aggiunge a tutte le pagine HTML: pallino utente, bottone indietro, lingua e tema scuro
    if risposta.mimetype != "text/html" or risposta.direct_passthrough:
        return risposta
    html = risposta.get_data(as_text=True)
    if "</body>" not in html or 'id="barra-opzioni"' in html:
        return risposta
    lang = lingua()
    snippet = render_template_string(BARRA, lang=lang, percorso=quote(request.full_path.rstrip("?")))
    utente = utente_corrente()
    if utente and risposta.status_code == 200:
        dati = dict(link=url_for("account"), titolo="Il tuo account",
                    lettera=utente["nome"][:1].upper())
        dati["indietro_link"], dati["indietro_testo"] = passo_indietro()
        snippet = render_template_string(PALLINO, **dati) + snippet
    html = html.replace("</body>", snippet + "</body>", 1)
    html = html.replace("<head>", "<head>" + SCRIPT_TEMA, 1)
    # percorsi assoluti: "../static/..." si rompe nelle pagine profonde come /1/3/10
    html = html.replace('"../static/', '"/static/').replace('"./static/', '"/static/')
    if lang != "it":
        html = traduci(html, lang)
    risposta.set_data(html)
    return risposta


@app.route("/lingua/<codice>")
def cambia_lingua(codice):
    destinazione = request.args.get("next", "/")
    if not destinazione.startswith("/") or destinazione.startswith("//"):
        destinazione = "/"
    risposta = redirect(destinazione)
    risposta.set_cookie("lingua", codice if codice in ("en", "zh") else "it", max_age=60 * 60 * 24 * 365)
    return risposta


@app.context_processor
def inietta_utente():
    # rende disponibile `utente` in tutti i template (None se non ha fatto l'accesso)
    return {"utente": utente_corrente()}


# ---------------------------------------------------------------- pagine del calcolatore
@app.route('/')
@richiede_accesso
def index():
    return render_template('index.html')


@app.route('/<size>')
@richiede_accesso
def lights(size):
    return render_template('lights.html', size=size)


@app.route('/<size>/<lights>')
@richiede_accesso
def electronics(size, lights):
    return render_template('electronics.html', size=size, lights=lights)


@app.route('/<size>/<lights>/<device>')
@richiede_accesso
def end(size, lights, device):
    risultato = result_calculate(int(size), int(lights), int(device))
    utente = utente_corrente()
    if utente:  # salva nella cronologia
        with db() as conn:
            conn.execute(
                "INSERT INTO calcoli (utente_id, casa, lampade, dispositivi, risultato, data) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (utente["id"], int(size), int(lights), int(device), risultato, ora()))
    return render_template('end.html', result=risultato)


# ---------------------------------------------------------------- registrazione / accesso
@app.route('/benvenuto')
def benvenuto():
    if utente_corrente():
        return redirect(url_for('index'))
    return render_template('benvenuto.html')



@app.route('/registrati', methods=['GET', 'POST'])
def registrati():
    messaggi = []
    dati = {}
    successo = False
    if request.method == 'POST':
        dati = request.form.to_dict()
        nome = dati.get('nome', '').strip()
        cognome = dati.get('cognome', '').strip()
        email = dati.get('email', '').strip().lower()
        cf = dati.get('cf', '').strip().upper()
        password = request.form.get('password', '')
        password2 = request.form.get('password2', '')
        dati.pop('password', None)
        dati.pop('password2', None)
        ok = True

        if len(password) < 8:
            messaggi.append(("err", "La password deve avere almeno 8 caratteri."))
            ok = False
        elif password != password2:
            messaggi.append(("err", "Le due password non sono uguali."))
            ok = False

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            messaggi.append(("err", "Email non valida."))
            ok = False

        if dati.get('calcola'):
            try:
                nascita = date.fromisoformat(dati.get('nascita', ''))
                if dati.get('comune') == 'altro':
                    codice = dati.get('codice_comune', '')
                else:
                    codice = COMUNI[dati.get('comune')]
                cf = calcola_cf(nome, cognome, nascita, dati.get('sesso', 'M'), codice)
                dati['cf'] = cf
                dati['calcola'] = ''
            except (ValueError, KeyError) as errore:
                messaggi.append(("err", f"Non riesco a calcolare il codice fiscale: {errore}"))
                ok = False
        elif not valida_cf(cf):
            messaggi.append(("err", "Il codice fiscale non è valido. Controlla, oppure spunta «Non lo so, calcolalo»."))
            ok = False

        if ok:
            with db() as conn:
                esiste = conn.execute("SELECT id FROM utenti WHERE email = ?", (email,)).fetchone()
            if esiste:
                messaggi.append(("err", "Questa email è già registrata. Usa «Accedi»."))
                ok = False

        if ok:
            with db() as conn:
                cur = conn.execute(
                    "INSERT INTO utenti (nome, cognome, email, cf, creato, password_hash) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (nome, cognome, email, cf, ora(), generate_password_hash(password)))
                session["utente_id"] = cur.lastrowid
            try:
                inviata = invia_benvenuto(nome, email)
            except Exception:
                inviata = False
                messaggi.append(("err", "Registrazione ok, ma non sono riuscito a inviare l'email."))
            if inviata:
                messaggi.append(("ok", f"Grazie {nome}! Ti abbiamo inviato un'email di benvenuto."))
            elif not messaggi:
                messaggi.append(("ok", f"Grazie {nome}! (Invio email non configurato.)"))
            successo = True

    return render_template('register.html', messaggi=messaggi, dati=dati,
                           comuni=list(COMUNI), successo=successo)


@app.route('/accedi', methods=['GET', 'POST'])
def accedi():
    errore = None
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        with db() as conn:
            riga = conn.execute("SELECT id, password_hash FROM utenti WHERE email = ?",
                                (email,)).fetchone()
        if riga and riga["password_hash"] and check_password_hash(riga["password_hash"], password):
            session.clear()
            session["utente_id"] = riga["id"]
            return redirect(url_for('index'))
        errore = "Email o password sbagliata."
    return render_template('login.html', errore=errore, info=None)


# ---------------------------------------------------------------- password dimenticata
def _serializzatore():
    return URLSafeTimedSerializer(app.secret_key, salt="reimposta-password")


def crea_token(utente):
    # contiene un pezzetto della vecchia password: dopo il cambio il link smette di funzionare
    return _serializzatore().dumps({"id": utente["id"], "h": (utente["password_hash"] or "")[-12:]})


def utente_da_token(token):
    try:
        dati = _serializzatore().loads(token, max_age=3600)  # vale 1 ora
    except BadData:
        return None
    with db() as conn:
        riga = conn.execute("SELECT * FROM utenti WHERE id = ?", (dati["id"],)).fetchone()
    if riga is None or (riga["password_hash"] or "")[-12:] != dati["h"]:
        return None
    return riga


@app.route('/password-dimenticata', methods=['GET', 'POST'])
def password_dimenticata():
    info = None
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        with db() as conn:
            riga = conn.execute("SELECT * FROM utenti WHERE email = ?", (email,)).fetchone()
        if riga:
            base = os.environ.get("BASE_URL", "").rstrip("/") or request.url_root.rstrip("/")
            link = f"{base}/reimposta/{crea_token(riga)}"
            try:
                inviata = invia_reset(riga["nome"], riga["email"], link)
            except Exception:
                inviata = False
            if not inviata and app.debug:
                print("LINK PER REIMPOSTARE LA PASSWORD:", link)  # solo in prova, sul tuo computer
        # stessa risposta sempre, così nessuno scopre chi è registrato
        info = ("Se l'email è registrata, ti abbiamo mandato un link per reimpostare la password. "
                "Controlla anche lo spam. Il link vale 1 ora.")
    return render_template('password_dimenticata.html', info=info)


@app.route('/reimposta/<token>', methods=['GET', 'POST'])
def reimposta(token):
    utente = utente_da_token(token)
    if utente is None:
        return render_template('reimposta.html', valido=False, errore=None)
    errore = None
    if request.method == 'POST':
        password = request.form.get('password', '')
        password2 = request.form.get('password2', '')
        if len(password) < 8:
            errore = "La password deve avere almeno 8 caratteri."
        elif password != password2:
            errore = "Le due password non sono uguali."
        else:
            with db() as conn:
                conn.execute("UPDATE utenti SET password_hash = ? WHERE id = ?",
                             (generate_password_hash(password), utente["id"]))
            session.clear()
            return render_template('login.html', errore=None, info="Password cambiata! Ora puoi accedere.")
    return render_template('reimposta.html', valido=True, errore=errore)


@app.route('/esci', methods=['POST'])
def esci():
    session.clear()
    return redirect(url_for('benvenuto'))


# ---------------------------------------------------------------- area personale
@app.route('/account')
def account():
    utente = utente_corrente()
    if not utente:
        return redirect(url_for('registrati'))
    with db() as conn:
        righe = conn.execute(
            "SELECT * FROM calcoli WHERE utente_id = ? ORDER BY id DESC", (utente["id"],)).fetchall()
    cronologia = [{
        "data": r["data"],
        "casa": NOMI_CASA.get(r["casa"], r["casa"]),
        "lampade": NOMI_LAMPADE.get(r["lampade"], r["lampade"]),
        "dispositivi": NOMI_DISPOSITIVI.get(r["dispositivi"], r["dispositivi"]),
        "risultato": r["risultato"],
    } for r in righe]
    return render_template('account.html', utente=utente, cronologia=cronologia,
                           admin=e_admin(utente))


@app.route('/admin')
@richiede_accesso
def admin():
    if not e_admin(utente_corrente()):
        abort(404)  # per tutti gli altri la pagina non esiste
    with db() as conn:
        utenti = conn.execute(
            "SELECT u.id, u.nome, u.cognome, u.email, u.cf, u.creato, "
            "(SELECT COUNT(*) FROM calcoli c WHERE c.utente_id = u.id) AS n_calcoli "
            "FROM utenti u ORDER BY u.id DESC").fetchall()
        messaggi = conn.execute(
            "SELECT c.data, u.nome, u.cognome, u.email, c.testo "
            "FROM contatti c JOIN utenti u ON u.id = c.utente_id ORDER BY c.id DESC").fetchall()
    return render_template('admin.html', utenti=utenti, messaggi=messaggi)


@app.route('/contatti', methods=['POST'])
def contatti():
    utente = utente_corrente()
    if not utente:
        return redirect(url_for('registrati'))
    testo = request.form.get('messaggio', '').strip()
    if not testo:
        flash("Scrivi un messaggio prima di inviare.", "err")
    else:
        with db() as conn:
            conn.execute("INSERT INTO contatti (utente_id, testo, data) VALUES (?, ?, ?)",
                         (utente["id"], testo, ora()))
        try:
            invia_contatto(utente, testo)
        except Exception:
            pass
        flash("Messaggio ricevuto, grazie! Ti risponderemo presto.", "ok")
    return redirect(url_for('account') + "#contatti")


init_db()

if __name__ == '__main__':
    app.run(debug=True)

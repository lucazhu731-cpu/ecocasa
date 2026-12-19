import re
import unicodedata

MESI = "ABCDEHLMPRST"
DISPARI = {
    **dict(zip("0123456789", [1, 0, 5, 7, 9, 13, 15, 17, 19, 21])),
    **dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ",
               [1, 0, 5, 7, 9, 13, 15, 17, 19, 21, 2, 4, 18, 20, 11, 3, 6, 8, 12, 14, 16, 10, 22, 25, 24, 23])),
}

# Alcuni comuni (codice catastale). Per gli altri si inserisce il codice a mano.
COMUNI = {
    "Treviso": "L407", "Venezia": "L736", "Padova": "G224", "Verona": "L781",
    "Milano": "F205", "Roma": "H501", "Torino": "L219", "Napoli": "F839",
    "Bologna": "A944", "Firenze": "D612", "Cina (Stato estero)": "Z210",
}


def _pulisci(testo):
    testo = unicodedata.normalize("NFKD", testo)
    testo = "".join(c for c in testo if not unicodedata.combining(c))
    return re.sub(r"[^A-Z]", "", testo.upper())


def _consonanti(s):
    return [c for c in s if c not in "AEIOU"]


def _vocali(s):
    return [c for c in s if c in "AEIOU"]


def _cognome(cognome):
    s = _pulisci(cognome)
    return ("".join(_consonanti(s) + _vocali(s)) + "XXX")[:3]


def _nome(nome):
    s = _pulisci(nome)
    cons = _consonanti(s)
    if len(cons) >= 4:
        return cons[0] + cons[2] + cons[3]
    return ("".join(cons + _vocali(s)) + "XXX")[:3]


def _controllo(quindici):
    totale = 0
    for i, c in enumerate(quindici):
        if i % 2 == 0:
            totale += DISPARI[c]
        else:
            totale += int(c) if c.isdigit() else ord(c) - 65
    return chr(65 + totale % 26)


def calcola_cf(nome, cognome, data_nascita, sesso, codice_catastale):
    """data_nascita: datetime.date; sesso: 'M' o 'F'; codice_catastale es. 'L407'."""
    codice_catastale = codice_catastale.strip().upper()
    if not re.fullmatch(r"[A-Z]\d{3}", codice_catastale):
        raise ValueError("Codice del comune non valido (es. L407)")
    giorno = data_nascita.day + (40 if sesso == "F" else 0)
    parziale = (
        _cognome(cognome) + _nome(nome)
        + f"{data_nascita.year % 100:02d}" + MESI[data_nascita.month - 1]
        + f"{giorno:02d}" + codice_catastale
    )
    return parziale + _controllo(parziale)


def valida_cf(cf):
    cf = cf.strip().upper()
    if not re.fullmatch(r"[A-Z0-9]{15}[A-Z]", cf):
        return False
    try:
        return _controllo(cf[:15]) == cf[15]
    except KeyError:
        return False

# EcoCasa – Calcolatore di efficienza energetica

Sito in **Python + Flask** che calcola quanta energia consuma una casa in base a metri quadri, luci e apparecchi elettronici.
Progetto di Luca T. (corso Python Pro di Kodland).

- Registrazione e login degli utenti (database SQLite)
- Calcolo dei consumi in più passaggi
- Sito in più lingue
- Recupero password via e-mail

## Come avviarlo

```bash
pip install flask itsdangerous
export SECRET_KEY="una-chiave-segreta"
# facoltativo, per le e-mail:
export GMAIL_USER="il-tuo-indirizzo@gmail.com"
export GMAIL_APP_PASSWORD="la-tua-password-per-le-app"
python3 main.py
```

Le password e il database **non** sono nel repository.

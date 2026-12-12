import smtplib
import time
from email.message import EmailMessage

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL = "patrickmisamu77@gmail.com"

# ⚠️ Remplace les 16 x par TON mot de passe d'application (sans espaces)
APP_PASSWORD = "szhwjbdzylyutxxa"   # ← MODIFIE ICI

DESTINATAIRE = "patrickmisamu77@gmail.com"
INTERVALLE = 10
compteur = 0


def envoyer_mail(numero: int):
    msg = EmailMessage()
    msg["Subject"] = f"Test automatique #{numero}"
    msg["From"] = EMAIL
    msg["To"] = DESTINATAIRE
    msg.set_content(
        f"Ceci est le mail automatique numéro {numero}.\n"
        f"Envoyé à {time.strftime('%Y-%m-%d %H:%M:%S')}."
    )
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
        server.starttls()
        server.login(EMAIL, APP_PASSWORD)
        server.send_message(msg)


def main():
    global compteur
    if APP_PASSWORD == "xxxxxxxxxxxxxxxx" or len(APP_PASSWORD) != 16:
        print(f"❌ Modifie APP_PASSWORD (16 caractères, actuellement {len(APP_PASSWORD)}).")
        return

    print(f"🚀 Envoi toutes les {INTERVALLE}s vers {DESTINATAIRE}. Ctrl+C pour arrêter.")
    try:
        while True:
            compteur += 1
            try:
                envoyer_mail(compteur)
                print(f"✅ [{time.strftime('%H:%M:%S')}] Mail #{compteur} envoyé.")
            except smtplib.SMTPAuthenticationError as e:
                print(f"❌ Auth refusée : mot de passe invalide/révoqué. {e}")
                return
            except smtplib.SMTPException as e:
                print(f"❌ Erreur SMTP au #{compteur} : {e}")
            except Exception as e:
                print(f"❌ Erreur inattendue : {e}")
            time.sleep(INTERVALLE)
    except KeyboardInterrupt:
        print(f"\n🛑 Arrêt. {compteur} mail(s) envoyé(s).")


if __name__ == "__main__":
    main()
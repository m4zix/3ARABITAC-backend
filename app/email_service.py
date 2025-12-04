import smtplib
from email.mime.text import MIMEText
from . import config

def send_email(to_email: str, subject: str, message: str):
    sender_email = config.settings.sender_email
    sender_password =  config.settings.sender_password # 

    msg = MIMEText(message)
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = to_email

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, to_email, msg.as_string())

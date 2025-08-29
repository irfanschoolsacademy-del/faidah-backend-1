import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# --- REPLACE WITH YOUR GMAIL DETAILS ---
SMTP_EMAIL = "mujtabaahmadisa@gmail.com"
SMTP_PASSWORD = "mwneuiqgoaftwtfc"  # Generate an app password in Google Account if 2FA enabled

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

def send_email(to_email, subject, body):
    msg = MIMEMultipart()
    msg['From'] = SMTP_EMAIL
    msg['To'] = to_email
    msg['Subject'] = subject

    msg.attach(MIMEText(body, 'plain'))
    server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
    server.starttls()
    server.login(SMTP_EMAIL, SMTP_PASSWORD)
    text = msg.as_string()
    server.sendmail(SMTP_EMAIL, to_email, text)
    server.quit()
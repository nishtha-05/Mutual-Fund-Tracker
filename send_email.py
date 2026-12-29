import os
import smtplib
import sys
from email.message import EmailMessage

subject = sys.argv[1]
body = sys.argv[2]

msg = EmailMessage()
msg["Subject"] = subject
msg["From"] = os.environ["EMAIL_USER"]
msg["To"] = os.environ["EMAIL_TO"]
msg.set_content(body)

with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
    server.login(os.environ["EMAIL_USER"], os.environ["EMAIL_APP_PASSWORD"])
    server.send_message(msg)

print("Email sent to", os.environ["EMAIL_TO"])
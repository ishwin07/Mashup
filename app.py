
from flask import Flask, render_template, request
from pyngrok import ngrok
import subprocess
import zipfile
import smtplib
from email.message import EmailMessage
import threading

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/generate", methods=["POST"])
def generate():

    singer = request.form["singer"]
    videos = request.form["videos"]
    duration = request.form["duration"]
    email = request.form["email"]

    threading.Thread(target=process_task,
                     args=(singer,videos,duration,email)).start()

    return "✅ Mashup is being created. You will receive email soon!"

def process_task(singer,videos,duration,email):

    output_name = "result.mp3"

    subprocess.run([
        "python",
        "102303644.py",
        singer,
        videos,
        duration,
        output_name
    ])

    zip_name = "mashup.zip"
    with zipfile.ZipFile(zip_name,"w") as z:
        z.write(f"output/{output_name}")

    send_email(email, zip_name)


def send_email(receiver, file):

    sender = "Sample_EMAIL@gmail.com"
    password = "Sample_APP_PASSWORD"

    msg = EmailMessage()
    msg["Subject"] = "Your Mashup File"
    msg["From"] = sender
    msg["To"] = receiver
    msg.set_content("Your mashup is attached.")

    with open(file,"rb") as f:
        msg.add_attachment(f.read(),
                           maintype="application",
                           subtype="zip",
                           filename=file)

    with smtplib.SMTP_SSL("smtp.gmail.com",465) as smtp:
        smtp.login(sender,password)
        smtp.send_message(msg)


public_url = ngrok.connect(5000)
print("Public URL:", public_url)

app.run(port=5000)

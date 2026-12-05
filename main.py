from flask import Flask
import ssl

app = Flask(__name__)

@app.route("/")
def inicio():
    return "<h1>Hello World!</h1>"

context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
context.load_cert_chain("certificados/server.crt", "certificados/server.key")
context.load_verify_locations("certificados/ca.crt")
context.verify_mode = ssl.CERT_REQUIRED
context.minimum_version = ssl.TLSVersion.TLSv1_3

app.run(host="0.0.0.0", port=4433, ssl_context=context)
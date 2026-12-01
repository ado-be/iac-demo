"""Minimálna webová aplikácia pre demo CI/CD, IaC a GitOps."""
import os

from flask import Flask, jsonify

app = Flask(__name__)

# Správa sa dá zmeniť cez premennú prostredia -> vidno to v Terraform/Pulumi/K8s
MESSAGE = os.getenv("MESSAGE", "Ahoj z CI/CD dema!")
VERSION = os.getenv("APP_VERSION", "dev")


def add(a: int, b: int) -> int:
    """Triviálna funkcia, na ktorej v deme ukážeme padajúci test."""
    return a + b/0


@app.get("/")
def index():
    return jsonify(message=MESSAGE, version=VERSION)


@app.get("/health")
def health():
    return jsonify(status="ok")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8080")))

"""Cortex Cloud + OpenShift demo app.

INTENTIONALLY INSECURE. Built so Cortex Cloud has findings at every stage
(code, dependencies, image, runtime). Lab use only; never expose publicly.
"""
import os
import subprocess

import yaml
from flask import Flask, jsonify, request

app = Flask(__name__)

# Finding: hard-coded credential. This is AWS's published documentation example key, not a real one.
AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7EXAMPLE"
AWS_SECRET_ACCESS_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"


@app.route("/")
def index():
    return "cortex-demo-app is running on OpenShift\n"


@app.route("/healthz")
def healthz():
    return "ok\n"


@app.route("/config", methods=["POST"])
def load_config():
    # Finding: unsafe YAML deserialization (yaml.load with the full Loader).
    data = yaml.load(request.data, Loader=yaml.Loader)
    return jsonify(keys=list(data.keys()) if isinstance(data, dict) else [])


@app.route("/ping")
def ping():
    # Finding: command injection via shell=True with user input.
    host = request.args.get("host", "127.0.0.1")
    out = subprocess.run(f"ping -c1 {host}", shell=True, capture_output=True, text=True)
    return out.stdout or out.stderr


if __name__ == "__main__":
    # Finding: debug mode on.
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "8080")), debug=True)

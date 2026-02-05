from flask import Flask, jsonify

app = Flask(__name__)

# Status storage
status = {
    "fall": False
}

@app.route("/update/<state>")
def update(state):
    if state == "true":
        status["fall"] = True
    else:
        status["fall"] = False

    return "Updated"

@app.route("/status")
def get_status():
    return jsonify(status)

app.run(host="0.0.0.0", port=5000)

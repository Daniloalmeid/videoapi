from flask import Flask, request, jsonify
import uuid

app = Flask(__name__)

jobs = {}

@app.route("/")
def home():
    return "videoapi ok"


@app.route("/render", methods=["POST"])
def render():
    data = request.json

    job_id = str(uuid.uuid4())

    jobs[job_id] = {
        "status": "queued",
        "image": data["image"],
        "audio": data["audio"],
        "video": None
    }

    return jsonify({
        "job_id": job_id,
        "status": "queued"
    })


@app.route("/status/<job_id>")
def status(job_id):
    return jsonify(jobs.get(job_id, {"error": "not found"}))


# 🔥 ISSO É O MAIS IMPORTANTE
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
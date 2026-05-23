from flask import Flask, request, jsonify
import uuid

app = Flask(__name__)

JOBS = []

@app.route("/render", methods=["POST"])
def render():
    data = request.json

    job = {
        "job_id": str(uuid.uuid4()),
        "image": data["image"],
        "audio": data["audio"],
        "status": "queued",
        "video": None
    }

    JOBS.append(job)

    return jsonify(job)

@app.route("/job/queued", methods=["GET"])
def get_job():
    for job in JOBS:
        if job["status"] == "queued":
            return jsonify(job)

    return jsonify(None)

@app.route("/job/done", methods=["POST"])
def done():
    data = request.json

    for job in JOBS:
        if job["job_id"] == data["job_id"]:
            job["status"] = "done"
            job["video"] = data["video"]

    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
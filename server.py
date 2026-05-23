from flask import Flask, request, jsonify
import uuid

app = Flask(__name__)

# memória simples (depois pode virar banco tipo Supabase)
JOBS = {}

# criar job
@app.route("/render", methods=["POST"])
def create_job():
    data = request.json

    job_id = str(uuid.uuid4())

    JOBS[job_id] = {
        "status": "queued",
        "image": data.get("image"),
        "audio": data.get("audio"),
        "video": None
    }

    return jsonify({
        "job_id": job_id,
        "status": "queued"
    })


# consultar status
@app.route("/status/<job_id>", methods=["GET"])
def get_status(job_id):
    job = JOBS.get(job_id)

    if not job:
        return jsonify({"error": "not found"}), 404

    return jsonify(job)


# endpoint auxiliar (worker usa depois)
@app.route("/update/<job_id>", methods=["POST"])
def update_job(job_id):
    data = request.json

    if job_id in JOBS:
        JOBS[job_id].update(data)
        return jsonify({"ok": True})

    return jsonify({"error": "not found"}), 404


# health check (Render gosta disso)
@app.route("/", methods=["GET"])
def home():
    return "API OK"


if __name__ == "__main__":
    import os
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
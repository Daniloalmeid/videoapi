from flask import Flask, request, jsonify
import uuid
import threading
import subprocess
import os

app = Flask(__name__)

# memória simples (sem Redis)
jobs = {}

# -------------------------
# WORKER FFmpeg
# -------------------------
def process_job(job_id, image_url, audio_url):
    try:
        jobs[job_id]["status"] = "processing"

        output_path = f"/tmp/{job_id}.mp4"

        cmd = [
            "ffmpeg",
            "-y",
            "-loop", "1",
            "-i", image_url,
            "-i", audio_url,
            "-c:v", "libx264",
            "-tune", "stillimage",
            "-c:a", "aac",
            "-b:a", "192k",
            "-pix_fmt", "yuv420p",
            "-shortest",
            "-r", "30",
            "-s", "1080x1920",
            output_path
        ]

        subprocess.run(cmd, check=True)

        jobs[job_id]["status"] = "done"
        jobs[job_id]["video"] = output_path

    except Exception as e:
        jobs[job_id]["status"] = "error"
        jobs[job_id]["error"] = str(e)


# -------------------------
# CREATE JOB
# -------------------------
@app.route("/render", methods=["POST"])
def render():
    data = request.json

    job_id = str(uuid.uuid4())

    jobs[job_id] = {
        "status": "queued",
        "video": None,
        "error": None,
        "audio": data.get("audio"),
        "image": data.get("image")
    }

    thread = threading.Thread(
        target=process_job,
        args=(job_id, data["image"], data["audio"])
    )
    thread.start()

    return jsonify({
        "job_id": job_id,
        "status": "queued"
    })


# -------------------------
# STATUS
# -------------------------
@app.route("/status/<job_id>", methods=["GET"])
def status(job_id):
    job = jobs.get(job_id)

    if not job:
        return jsonify({"error": "not found"}), 404

    return jsonify(job)


# -------------------------
# HEALTH CHECK
# -------------------------
@app.route("/", methods=["GET"])
def home():
    return "FFmpeg API OK"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
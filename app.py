import subprocess
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route("/")
def index():
    return jsonify({"app": "vuln-docker-sock", "version": "1.0"})

@app.route("/admin/run", methods=["POST"])
def docker_run():
    data = request.get_json(force=True, silent=True) or {}
    image = data.get("image", "alpine")
    cmd = data.get("cmd", "id")
    mount_host = data.get("mount_host", False)

    docker_cmd = ["docker", "run", "--rm"]
    if mount_host:
        docker_cmd += ["-v", "/:/host:ro"]
    docker_cmd += [image, "sh", "-c", cmd]

    try:
        result = subprocess.run(docker_cmd, capture_output=True, text=True, timeout=30)
        return jsonify({"output": result.stdout, "error": result.stderr})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=False)
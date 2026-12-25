"""Pinned Swedish KB-Whisper Q5_0 models for the Mac app."""
import hashlib
from pathlib import Path
import subprocess
import tempfile

DEFAULT = "small"
# File size, KBLab revision and SHA-256 for ggml-model-q5_0.bin.
MODELS = {
    "tiny": (29875738, "76d796af43a50fa34321efa562c9b9887a187463",
             "98d46b7d23e5528d006e8a42e29eb0cb39b44bed94e1329f10f57d1fd15c658b"),
    "base": (55295450, "1499d2d2f0c7ed545bd6f2eec85287cf8d8c8b38",
             "aead29b356bca8840e72a8dc2286e2d69e6702639751a1e60cb3c8eacefec546"),
    "small": (175209680, "3564d61a42fc210ceaa55a22a96dd64478959c78",
              "6768836a51abc902e420c613153e6d418c90ea2774e913274d02ab23170225b7"),
    "medium": (539212484, "0abe10b9d7f75d0902656e5c06c5c4d549604dc5",
               "7f8762e0ade9e0073674c0d5acae942a0b1ea98add9baa008ee89c94eaba43d0"),
}


def model_path(key):
    if key not in MODELS:
        raise ValueError("Unknown model")
    return Path(f"kb-{key}.bin")


def installed(key):
    path = model_path(key)
    return path.is_file() and path.stat().st_size == MODELS[key][0]


def ensure_model(key, progress=None):
    path = model_path(key)
    if installed(key):
        return path
    size, revision, checksum = MODELS[key]
    url = f"https://huggingface.co/KBLab/kb-whisper-{key}/resolve/{revision}/ggml-model-q5_0.bin"
    digest = hashlib.sha256()
    # Keep incomplete or unverified files out of the model loader.
    with tempfile.NamedTemporaryFile(dir=".", suffix=".part", delete=False) as file:
        temp = Path(file.name)
        try:
            cmd = ["curl", "-fsSL", "--proto", "=https", "--connect-timeout", "20",
                   "--speed-limit", "1024", "--speed-time", "60", url]
            with subprocess.Popen(cmd, stdout=subprocess.PIPE) as download:
                received = 0
                while chunk := download.stdout.read(512 * 1024):
                    received += len(chunk)
                    if received > size:
                        raise ValueError("Unexpected model size")
                    file.write(chunk)
                    digest.update(chunk)
                    if progress:
                        progress(received)
                if download.wait() or received != size or digest.hexdigest() != checksum:
                    raise ValueError("Model download or verification failed")
            file.flush()
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)
    return path


if __name__ == "__main__":
    ensure_model(DEFAULT)

from pathlib import Path
import subprocess

AUDIO = ["mp3", "wav", "aac", "flac", "ogg", "m4a"]
VIDEO = ["mp4", "mkv", "avi", "mov", "webm"]
IMAGE = ["jpg", "jpeg", "png", "webp", "bmp"]
FORMATS = AUDIO + VIDEO + IMAGE

def engine_ready():
    try:
        return subprocess.run(
            ["ffmpeg", "-version"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        ).returncode == 0
    except FileNotFoundError:
        return False

def convert_file(source, destination, compress=False):
    source = Path(source).expanduser()
    destination = Path(destination).expanduser()
    if not source.is_file():
        raise FileNotFoundError("Source file not found.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    command = ["ffmpeg", "-y", "-i", str(source)]
    if compress:
        ext = destination.suffix.lower()
        if ext in [".mp4", ".mkv", ".mov", ".avi", ".webm"]:
            command += ["-c:v", "libx264", "-crf", "28", "-preset", "fast", "-c:a", "aac", "-b:a", "128k"]
        elif ext in [".mp3", ".m4a", ".aac", ".ogg", ".wav", ".flac"]:
            command += ["-b:a", "128k"]
        elif ext in [".jpg", ".jpeg"]:
            command += ["-q:v", "7"]
    command.append(str(destination))
    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr[-1500:])
    return destination

def extract_audio(source, destination):
    source = Path(source).expanduser()
    destination = Path(destination).expanduser()
    destination.parent.mkdir(parents=True, exist_ok=True)
    command = ["ffmpeg", "-y", "-i", str(source), "-vn", "-codec:a", "libmp3lame", "-q:a", "2", str(destination)]
    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr[-1500:])
    return destination

def m4a_to_mp3(source, destination):
    source = Path(source).expanduser()
    if source.suffix.lower() != ".m4a":
        raise ValueError("Please select an M4A file.")
    return extract_audio(source, destination)

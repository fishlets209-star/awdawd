import os
import re
import tempfile
from pathlib import Path

import yt_dlp
from flask import Flask, render_template, send_file, url_for

app = Flask(__name__)

YOUTUBE_HOSTS = ("youtube.com", "youtu.be", "www.youtube.com", "m.youtube.com")


def is_youtube_url(url: str) -> bool:
    return bool(re.match(r"^https?://", url.strip(), re.I)) and any(
        host in url.lower() for host in YOUTUBE_HOSTS
    )


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/convert")
def convert():
    url = __import__("flask").request.form.get("url", "").strip()
    if not is_youtube_url(url):
        return render_template("index.html", error="Please enter a valid YouTube link."), 400

    temp_dir = tempfile.TemporaryDirectory(prefix="yt_mp3_")
    output_template = str(Path(temp_dir.name) / "%(title)s.%(ext)s")
    options = {
        "format": "bestaudio/best",
        "outtmpl": output_template,
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }],
    }

    try:
        with yt_dlp.YoutubeDL(options) as downloader:
            info = downloader.extract_info(url, download=True)

        title = info.get("title", "audio")
        mp3_files = list(Path(temp_dir.name).glob("*.mp3"))
        if not mp3_files:
            raise RuntimeError("MP3 conversion did not produce a file.")

        response = send_file(
            mp3_files[0],
            as_attachment=True,
            download_name=f"{title}.mp3",
            mimetype="audio/mpeg",
        )
        response.call_on_close(temp_dir.cleanup)
        return response
    except Exception:
        temp_dir.cleanup()
        return render_template(
            "index.html",
            error="We couldn't convert that link. It may be private, unavailable, or copyright restricted.",
        ), 400


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))

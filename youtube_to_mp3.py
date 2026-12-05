import sys

import yt_dlp


def download_mp3(url: str, output_directory: str = "downloads") -> None:
    options = {
        "format": "bestaudio/best",
        "outtmpl": f"{output_directory}/%(title)s.%(ext)s",
        "paths": {"home": output_directory},
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ],
    }

    with yt_dlp.YoutubeDL(options) as downloader:
        downloader.download([url])


if __name__ == "__main__":
    video_url = sys.argv[1].strip() if len(sys.argv) > 1 else input("Paste a YouTube link: ").strip()

    if not video_url:
        raise SystemExit("Please provide a YouTube link.")

    try:
        download_mp3(video_url)
        print("Done! The MP3 was saved in the downloads folder.")
    except Exception as error:
        raise SystemExit(f"Could not download or convert the video: {error}")

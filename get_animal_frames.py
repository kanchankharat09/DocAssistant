"""
Get animal images from YouTube videos, for annotation.

Steps:
1. Download each video (yt-dlp).
2. Save one frame every N seconds (OpenCV).

Install:
    pip install yt-dlp opencv-python

Run:
    python get_animal_frames.py "https://www.youtube.com/watch?v=VIDEO_ID" lion
    python get_animal_frames.py urls.txt tiger --every 2

First argument : a YouTube link, OR a .txt file with one link per line
Second argument: animal name (used for folder and file names)
"""

import argparse
import os

import cv2
from yt_dlp import YoutubeDL


def download_video(url, video_folder):
    """Download one video and return the file path."""
    os.makedirs(video_folder, exist_ok=True)
    options = {
        # mp4 up to 720p is enough for annotation
        "format": "mp4[height<=720]/best[height<=720]",
        "outtmpl": os.path.join(video_folder, "%(id)s.%(ext)s"),
        "quiet": True,
    }
    with YoutubeDL(options) as ydl:
        info = ydl.extract_info(url, download=True)
        return ydl.prepare_filename(info)


def save_frames(video_path, image_folder, animal, every_seconds):
    """Save one frame every `every_seconds` seconds. Return how many were saved."""
    os.makedirs(image_folder, exist_ok=True)

    video = cv2.VideoCapture(video_path)
    fps = video.get(cv2.CAP_PROP_FPS)
    if fps <= 0:
        fps = 25  # fallback if fps is not found

    step = int(fps * every_seconds)  # frames to skip between saves
    video_name = os.path.splitext(os.path.basename(video_path))[0]

    frame_number = 0
    saved = 0
    while True:
        ok, frame = video.read()
        if not ok:
            break  # end of video
        if frame_number % step == 0:
            file_name = f"{animal}_{video_name}_{frame_number:06d}.jpg"
            cv2.imwrite(os.path.join(image_folder, file_name), frame)
            saved += 1
        frame_number += 1

    video.release()
    return saved


def read_urls(source):
    """source is either one link or a text file with many links."""
    if os.path.isfile(source):
        with open(source) as f:
            return [line.strip() for line in f if line.strip()]
    return [source]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", help="YouTube link or .txt file of links")
    parser.add_argument("animal", help="animal name, e.g. lion")
    parser.add_argument("--every", type=float, default=1.0,
                        help="save one frame every N seconds (default 1)")
    parser.add_argument("--out", default="dataset", help="output folder")
    args = parser.parse_args()

    video_folder = os.path.join(args.out, "videos")
    image_folder = os.path.join(args.out, "images", args.animal)

    total = 0
    for url in read_urls(args.source):
        try:
            print("Downloading:", url)
            video_path = download_video(url, video_folder)
            count = save_frames(video_path, image_folder, args.animal, args.every)
            print(f"  saved {count} frames")
            total += count
        except Exception as error:
            print("  failed:", error)  # skip bad link, continue with the rest

    print(f"Done. {total} images in {image_folder}")


if __name__ == "__main__":
    main()

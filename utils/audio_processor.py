import os
import shutil
from pathlib import Path


def _find_ffmpeg_bin_dir() -> str | None:
    ffmpeg_path = shutil.which("ffmpeg")
    if ffmpeg_path:
        return str(Path(ffmpeg_path).resolve().parent)

    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        winget_packages_dir = Path(local_app_data) / "Microsoft" / "WinGet" / "Packages"
        if winget_packages_dir.exists():
            for executable_name in ("ffmpeg.exe", "ffprobe.exe"):
                matches = list(winget_packages_dir.rglob(executable_name))
                if matches:
                    return str(matches[0].resolve().parent)

    return None


FFMPEG_BIN_DIR = _find_ffmpeg_bin_dir()

if FFMPEG_BIN_DIR:
    os.environ["PATH"] = FFMPEG_BIN_DIR + os.pathsep + os.environ.get("PATH", "")

import yt_dlp
from pydub import AudioSegment

if FFMPEG_BIN_DIR:
    AudioSegment.converter = str(Path(FFMPEG_BIN_DIR) / "ffmpeg.exe")
    AudioSegment.ffprobe = str(Path(FFMPEG_BIN_DIR) / "ffprobe.exe")
 

DOWNLOAD_DIR = 'Downloads'
os.makedirs(DOWNLOAD_DIR,exist_ok = True)

def download_youtube_audio(url :str) ->str:
    print("Inside download")
    output_path = os.path.join(DOWNLOAD_DIR, "%(title)s.%(ext)s")
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_path,
        "quiet": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info)
    return filename



def convert_to_wav(input_path: str) -> str:
    """Convert any audio/video file to WAV format using pydub."""
    print("Inside convert to wav")
    output_path = os.path.splitext(input_path)[0] + "_converted.wav"

    audio = AudioSegment.from_file(input_path)
    audio = audio.set_channels(1).set_frame_rate(16000)

    audio.export(output_path, format="wav")

    # Delete original input file after successful conversion
    if os.path.exists(output_path):
        os.remove(input_path)

    return output_path



def chunk_audio(wav_path: str, max_size_mb: int = 20) -> list:
    print("Inside chunking")

    audio = AudioSegment.from_wav(wav_path)

    # WAV size estimation
    bytes_per_second = (
        audio.frame_rate *
        audio.sample_width *
        audio.channels
    )

    max_size_bytes = max_size_mb * 1024 * 1024

    # Duration per chunk based on max size
    chunk_duration_sec = max_size_bytes / bytes_per_second

    chunk_ms = int(chunk_duration_sec * 1000)

    chunks = []

    base_name = os.path.splitext(wav_path)[0]

    for i, start in enumerate(range(0, len(audio), chunk_ms)):

        chunk = audio[start:start + chunk_ms]

        chunk_path = f"{base_name}_chunk_{i}.wav"

        chunk.export(chunk_path, format="wav")

        size_mb = os.path.getsize(chunk_path) / (1024 * 1024)

        print(f"Completed chunk {i} -> {size_mb:.2f} MB")

        chunks.append(chunk_path)

    # Delete original file after successful chunking
    if os.path.exists(wav_path):
        os.remove(wav_path)

    return chunks

def process_input(source: str) -> list:
    if source.startswith("http://") or source.startswith("https://"):
        print("Detected YouTube URL. Downloading audio...")
        wav_path = convert_to_wav(download_youtube_audio(source))
    else:
        print("Detected local file. Converting to WAV...")
        wav_path = convert_to_wav(source)

    print("Chunking audio...")
    chunks = chunk_audio(wav_path)
    print(f"Audio ready — {len(chunks)} chunk(s) created.")
    return chunks
 
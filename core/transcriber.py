import os
import sys
from pathlib import Path
from groq import Groq
from dotenv import load_dotenv
load_dotenv() 

if __package__ is None or __package__ == "":
    sys.path.append(str(Path(__file__).resolve().parents[1]))

import whisper 

WHISPER_MODEL = os.getenv("WHISPER_MODEL","small")
_model = None

client = None

def get_groq_client():
    global client
    if client is None:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise RuntimeError("GROQ_API_KEY not set. Set the GROQ_API_KEY environment variable to use Groq transcriptions.")
        client = Groq(api_key=api_key)
    return client


def get_whisper_model():
    global _model
    if _model is None:
        _model = whisper.load_model(WHISPER_MODEL)
    return _model


def transcribe_chunk_groq(chunk_path: str, translate: bool = False) -> str:
    client = get_groq_client()
    with open(chunk_path, "rb") as audio_file:
        result = client.audio.transcriptions.create(
            file=audio_file,
            model="whisper-large-v3-turbo",
            response_format="text",
        )
    return str(result)


def transcribe_all(chunks : list , translate : bool = False):
    
    full_transcript = ""

    use_groq = bool(os.getenv("GROQ_API_KEY"))
    print(f"use_groq = {use_groq}")
    for i , chunk in enumerate(chunks):
        print(f"Transcribing chunks {i+1}")
        if use_groq:
            text = transcribe_chunk_groq(chunk,translate)
        else:
            model = get_whisper_model()
            result = model.transcribe(chunk, task="translate" if translate else "transcribe")
            text = result.get("text", "")
        print(f"Transcribed chunks {i+1}")
        full_transcript += text + " "
        
    print("Transcription completed")

    return full_transcript


 
"""
Speech Service (app/services/speech_service.py)
-----------------------------------------------
Handles:
  • Speech-to-Text  — converts uploaded audio to text via SpeechRecognition.
  • Text-to-Speech  — converts AI responses to mp3 via gTTS.

Keeping both in one service file because they share the "audio" domain.
"""

import os
import hashlib

import speech_recognition as sr
from gtts import gTTS
from flask import current_app


# ── Speech-to-Text ────────────────────────────────────────────────────

def transcribe_audio(audio_file_path: str, language: str = 'en') -> str:
    """
    Transcribe an audio file to text using Google's free STT API
    (via the SpeechRecognition library).

    Parameters
    ----------
    audio_file_path : str
        Absolute path to a .wav file.
    language : str
        BCP-47 language code (default 'en').

    Returns
    -------
    str
        The transcribed text.
    """
    recognizer = sr.Recognizer()

    with sr.AudioFile(audio_file_path) as source:
        audio_data = recognizer.record(source)

    try:
        text = recognizer.recognize_google(audio_data, language=language)
        return text
    except sr.UnknownValueError:
        return '[Could not understand the audio]'
    except sr.RequestError as exc:
        return f'[Speech recognition service error: {exc}]'


# ── Text-to-Speech ────────────────────────────────────────────────────

def synthesise_speech(text: str, language: str = 'en') -> str:
    """
    Convert text to an mp3 audio file.  Uses a content-hash filename so
    identical text is never re-synthesised.

    Parameters
    ----------
    text : str
        The text to convert.
    language : str
        BCP-47 language code.

    Returns
    -------
    str
        Absolute path to the generated .mp3 file.
    """
    cache_dir = current_app.config.get('TTS_CACHE_DIR', 'tts_cache')
    os.makedirs(cache_dir, exist_ok=True)

    # Deterministic filename → built-in caching
    text_hash = hashlib.md5(text.encode()).hexdigest()
    filename = f'{text_hash}.mp3'
    filepath = os.path.join(cache_dir, filename)

    if not os.path.exists(filepath):
        tts = gTTS(text=text, lang=language)
        tts.save(filepath)

    return filepath

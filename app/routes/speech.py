"""
Speech Routes (app/routes/speech.py)
-------------------------------------
REST endpoints for:
  • POST /speech/stt  — upload audio → get transcribed text
  • POST /speech/tts  — send text → get back mp3 audio file
"""

import os
from flask import Blueprint, request, jsonify, send_file, current_app
from flask_login import login_required
from werkzeug.utils import secure_filename

from app.services.speech_service import transcribe_audio, synthesise_speech

speech_bp = Blueprint('speech', __name__)

ALLOWED_EXTENSIONS = {'wav', 'mp3', 'ogg', 'flac', 'webm'}


def _allowed_file(filename: str) -> bool:
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@speech_bp.route('/stt', methods=['POST'])
@login_required
def speech_to_text():
    """Accept an audio file upload and return transcribed text."""
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400

    file = request.files['audio']
    if file.filename == '' or not _allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type'}), 400

    filename = secure_filename(file.filename)
    upload_dir = current_app.config['UPLOAD_FOLDER']
    filepath = os.path.join(upload_dir, filename)
    file.save(filepath)

    text = transcribe_audio(filepath)

    # Clean up uploaded file after processing
    os.remove(filepath)

    return jsonify({'text': text})


@speech_bp.route('/tts', methods=['POST'])
@login_required
def text_to_speech():
    """Accept text and return an mp3 audio file."""
    data = request.get_json(silent=True) or {}
    text = data.get('text', '').strip()

    if not text:
        return jsonify({'error': 'No text provided'}), 400

    mp3_path = synthesise_speech(text)
    return send_file(mp3_path, mimetype='audio/mpeg', as_attachment=False)

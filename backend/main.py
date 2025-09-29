from fastapi import FastAPI, UploadFile, File
from fastapi.responses import FileResponse, JSONResponse
import librosa, pretty_midi, os
from pydub import AudioSegment
import numpy as np

app = FastAPI()

@app.post("/convert-audio-to-midi")
async def convert_audio(file: UploadFile = File(...)):
    filename = file.filename
    base_name, ext = os.path.splitext(filename)
    upload_dir = "uploads"
    os.makedirs(upload_dir, exist_ok=True)

    # Guardar archivo original
    original_path = os.path.join(upload_dir, filename)
    with open(original_path, "wb") as f:
        f.write(await file.read())

    # Convertir a WAV si es MP3
    if ext.lower() == ".mp3":
        try:
            audio = AudioSegment.from_file(original_path)
            wav_path = os.path.join(upload_dir, base_name + ".wav")
            audio.export(wav_path, format="wav")
        except Exception as e:
            return JSONResponse(status_code=400, content={"error": f"No se pudo convertir MP3 a WAV: {str(e)}"})
    else:
        wav_path = original_path

    # Cargar audio
    try:
        y, sr = librosa.load(wav_path)
    except Exception as e:
        return JSONResponse(status_code=400, content={"error": f"No se pudo cargar el audio: {str(e)}"})

    # Detección de pitch con YIN
    try:
        f0 = librosa.yin(y, fmin=librosa.note_to_hz('C2'), fmax=librosa.note_to_hz('C7'))
        times = librosa.times_like(f0, sr=sr)
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": f"Error al detectar pitch: {str(e)}"})

    # Crear archivo MIDI
    midi = pretty_midi.PrettyMIDI()
    instrument = pretty_midi.Instrument(program=0)

    for i, pitch in enumerate(f0):
        if pitch > 0:
            start = times[i]
            end = start + 0.5
            midi_pitch = int(librosa.hz_to_midi(pitch))
            note = pretty_midi.Note(velocity=100, pitch=midi_pitch, start=start, end=end)
            instrument.notes.append(note)

    if not instrument.notes:
        return JSONResponse(status_code=200, content={"error": "No se detectaron notas válidas para generar MIDI."})

    midi.instruments.append(instrument)
    midi_path = os.path.join(upload_dir, base_name + ".mid")
    midi.write(midi_path)

    # Validar tamaño mínimo del archivo MIDI
    if os.path.getsize(midi_path) < 1000:
        return JSONResponse(status_code=500, content={"error": "El archivo MIDI generado es demasiado pequeño o inválido."})

    return FileResponse(midi_path, media_type="audio/midi", filename=os.path.basename(midi_path))
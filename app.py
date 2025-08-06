from flask import Flask, request, jsonify
from flask_cors import CORS
from vosk import Model, KaldiRecognizer
from pydub import AudioSegment
import os
import json
from pymongo import MongoClient
from datetime import datetime

MONGO_URI = "mongodb+srv://augzto:Atkzz240@cluster0.njsipnc.mongodb.net/?retryWrites=true&w=majority"
try:
    client = MongoClient(MONGO_URI)
    db = client["transcrições_DB"] 
    collection = db["transcrições"]
    print("Conectado ao MongoDB.")
except Exception as e:
    print(f"Erro ao conectar ao MongoDB: {e}")
    exit()

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = 'temp_uploads'
MODEL_PATH = "vosk-model-small-pt-0.3"
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(MODEL_PATH):
    exit()

print("Carregando o modelo Vosk...")
try:
    model = Model(MODEL_PATH)
    print("Modelo Vosk carregado com sucesso.")
except Exception as e:
    print(f"Erro ao carregar o modelo: {e}")
    exit()

def extract_audio_from_file(file_storage):
 
    original_path = os.path.join(app.config['UPLOAD_FOLDER'], file_storage.filename)
    file_storage.save(original_path)
    
    audio_path_wav = os.path.join(app.config['UPLOAD_FOLDER'], 'temp_audio.wav')
    
    try:
        audio_segment = AudioSegment.from_file(original_path)
        audio_segment = audio_segment.set_channels(1)
        audio_segment = audio_segment.set_frame_rate(16000) 
        audio_segment.export(audio_path_wav, format="wav")
        os.remove(original_path)
        return audio_path_wav
    except Exception as e:
        if os.path.exists(original_path):
            os.remove(original_path)
        if os.path.exists(audio_path_wav):
            os.remove(audio_path_wav)
        raise e

def transcribe_with_vosk(audio_path):
    recognizer = KaldiRecognizer(model, 16000)
    
    with open(audio_path, 'rb') as wf:
        audio_data = wf.read()

    recognizer.AcceptWaveform(audio_data)
    
    result_json = recognizer.FinalResult()
    result_dict = json.loads(result_json)
    
    return result_dict.get("text", "")

@app.route('/transcribe_text', methods=['POST'])
def transcribe_to_text_endpoint():

    if 'file' not in request.files:
        return jsonify({'error': 'Nenhum arquivo de áudio/vídeo enviado.'}), 400

    file = request.files['file']
    audio_path = None
  
    custom_description = request.form.get('description', '')

    try:
        audio_path = extract_audio_from_file(file)
        
        full_text = transcribe_with_vosk(audio_path)

        filename_to_save = custom_description if custom_description else file.filename

        transcription_doc = {
            "filename": filename_to_save,
            "transcription": full_text,
            "original_filename": file.filename,
            "timestamp": datetime.now()
        }
        
        collection.insert_one(transcription_doc)

        return jsonify({
            'message': 'Transcrição salva com sucesso!',
            'transcription': full_text,
            'filename_saved': filename_to_save
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro ao processar o arquivo: {str(e)}'}), 500
    finally:
        if audio_path and os.path.exists(audio_path):
            os.remove(audio_path)
            
if __name__ == '__main__':
    app.run(debug=True)
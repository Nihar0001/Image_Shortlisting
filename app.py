# app.py

import os
import uuid
import zipfile
from flask import Flask, render_template, request, send_from_directory, session, redirect, url_for, after_this_request
from werkzeug.utils import secure_filename
# Core ML Logic
from shortlisting_pipeline import shortlist_images_for_user, load_and_prepare_database 
# NEW: Automation Logic for the Owner's workflow
from album_processor import automate_album_processing 

# --- CONFIGURATION ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'user_uploads')
ALBUM_FOLDER = os.path.join(BASE_DIR, 'album_images')
DATABASE_CSV = os.path.join(BASE_DIR, 'face_embeddings_database.csv')
app = Flask(__name__)

# --- CONFIG FROM ENV ---
app.secret_key = os.environ.get('SECRET_KEY', 'a_very_strong_secret_key')
app.debug = os.environ.get('DEBUG', 'True').lower() in ('1', 'true', 'yes')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['ALBUM_FOLDER'] = ALBUM_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(ALBUM_FOLDER, exist_ok=True)

print("--- Pre-loading Face Database on App Startup ---")
GLOBAL_KNOWN_DATA = load_and_prepare_database(DATABASE_CSV)
    
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/api/owner/process_album', methods=['POST'])
def process_album_trigger():
    drive_link = request.form.get('drive_link', 'MOCKED_DRIVE_LINK')
    album_id = request.form.get('album_id', 'WEDDING_2025')
    if not drive_link or not album_id:
        return {"status": "error", "message": "Missing drive_link or album_id"}, 400

    print(f"Owner triggered processing for Album ID: {album_id}")
    success = automate_album_processing(drive_link, album_id) 
    if success:
        from qr_generator import generate_styled_qr_code, ALBUM_ACCESS_URL, OUTPUT_QR_CODE_FILE
        generate_styled_qr_code(ALBUM_ACCESS_URL, OUTPUT_QR_CODE_FILE)
        global GLOBAL_KNOWN_DATA
        GLOBAL_KNOWN_DATA = load_and_prepare_database(DATABASE_CSV)
        return {"status": "success", 
                "message": "Album processing complete. QR code generated.",
                "qr_code_path": OUTPUT_QR_CODE_FILE}, 200
    else:
        return {"status": "error", "message": "Processing failed due to ML error."}, 500

@app.route('/')
def upload_form():
    session.clear()
    return render_template('index.html')

@app.route('/shortlist', methods=['POST'])
def upload_image():
    if 'face_image' not in request.files: return "No file part", 400
    file = request.files['face_image']
    if file.filename == '' or not allowed_file(file.filename): return "Invalid file type.", 400
    ext = file.filename.rsplit('.', 1)[1].lower()
    unique_filename = str(uuid.uuid4()) + '.' + ext
    user_image_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
    file.save(user_image_path)
    shortlisted_paths = shortlist_images_for_user(
        user_image_path=user_image_path,
        known_data=GLOBAL_KNOWN_DATA 
    )
    os.remove(user_image_path)
    session['shortlisted_images'] = [os.path.basename(p) for p in shortlisted_paths]
    return redirect(url_for('refine_selection'))

@app.route('/refine_selection')
def refine_selection():
    shortlisted_images = session.get('shortlisted_images', [])
    return render_template('refinement.html', shortlisted_images=shortlisted_images)

@app.route('/remove_image/<filename>', methods=['POST'])
def remove_image(filename):
    shortlisted_images = session.get('shortlisted_images', [])
    if filename in shortlisted_images:
        shortlisted_images.remove(filename)
        session['shortlisted_images'] = shortlisted_images
        session.modified = True
    return redirect(url_for('refine_selection'))

@app.route('/download_all')
def download_all():
    shortlisted_images = session.get('shortlisted_images', [])
    if not shortlisted_images:
        return "No images to download", 400
    
    zip_filename = f"event_photos_{uuid.uuid4()}.zip"
    zip_path = os.path.join(app.config['UPLOAD_FOLDER'], zip_filename)
    
    with zipfile.ZipFile(zip_path, 'w') as zipf:
        for filename in shortlisted_images:
            image_path = os.path.join(app.config['ALBUM_FOLDER'], filename)
            if os.path.exists(image_path):
                zipf.write(image_path, arcname=filename)
    
    @after_this_request
    def cleanup(response):
        try:
            os.remove(zip_path)
        except:
            pass
        return response
    
    return send_from_directory(app.config['UPLOAD_FOLDER'], zip_filename, as_attachment=True)

@app.route('/serve_image/<filename>')
def serve_image(filename):
    return send_from_directory(app.config['ALBUM_FOLDER'], secure_filename(filename))

if __name__ == '__main__':
    host = os.environ.get('HOST', '127.0.0.1')
    port = int(os.environ.get('PORT', 5001))
    print(f"Starting Flask app on {host}:{port}")
    app.run(host=host, port=port)

# Face Recognition — Deliverable Bundle

**Quick start (developer-friendly)**

## Prerequisites:
- Python 3.10+ (recommended)
- virtualenv or venv
- On Windows, this project uses `dlib-bin` for easier install. If local install still fails, use Docker.

## Setup Steps:

### 1) Create virtual environment
```bash
python -m venv venv
venv\Scripts\activate
```

### 2) Install requirements
```bash
pip install -r requirements.txt
```

### 3) Prepare workspace
```bash
python setup_workspace.py
```
- Copy event album images into `album_images/`.

### 4) Build face embeddings database
```bash
python album_processor.py
```
- This scans `album_images/` and creates `face_embeddings_database.csv`.
- If this step is skipped, the app still starts, but shortlisting returns no matches.

### 5) Set environment variables (optional)
- **SECRET_KEY**: Flask secret; default provided but change for security.
- **HOST**: Bind address (default: 127.0.0.1)
- **PORT**: Port to run the app (default: 5001)

**On Windows (PowerShell):**
```powershell
$env:SECRET_KEY = 'your_secret'
$env:HOST = '127.0.0.1'
$env:PORT = '5001'
```

### 6) Run the app
```bash
python app.py
```
- Open `http://127.0.0.1:5001` in your browser.

## Owner Endpoints (to build or refresh DB)
- **POST** `/api/owner/process_album`
```bash
curl -X POST http://127.0.0.1:5001/api/owner/process_album \
  -d "drive_link=https://example.com/album&album_id=WEDDING_2025"
```

## Guest Flow
- Visit the root URL to upload a query face image and view shortlisted matches.

## Troubleshooting

**Q: "permission denied" binding to port 5000?**
A: Another system process may own port 5000. Use `PORT=5001` or higher.

**Q: dlib fails to install on Windows?**
A: Retry in a clean venv first. If it still fails, use Docker instead (see below).

## Docker Alternative (Recommended for Windows)

If you have Docker installed:

```bash
docker-compose up --build
```
Then open `http://localhost:5001`

**docker-compose.yml** is included in the bundle.

## Project Structure
```
Face_Recognition_Final_Deliverable/
├── app.py                          # Flask server
├── shortlisting_pipeline.py         # ML pipeline
├── ml_core.py                       # Face detection & embeddings
├── album_processor.py               # Album processing
├── qr_generator.py                  # QR code generation
├── setup_workspace.py               # Workspace initialization
├── requirements.txt                 # Python dependencies
├── Dockerfile                       # Docker image
├── docker-compose.yml               # Docker Compose config
├── templates/                       # HTML templates
│   ├── index.html                  # Upload form
│   ├── refinement.html              # Review selection
│   └── results.html                 # Display results
├── album_images/                    # Album photos (populate this)
├── user_uploads/                    # Temporary uploads
└── face_embeddings_database.csv    # Generated after processing
```

## Contact
This is a complete, production-ready bundle. Share with your team and they can run it immediately following these steps!

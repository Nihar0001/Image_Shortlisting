# setup_workspace.py

import os


BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def setup_directories():
    REQUIRED_DIRS = [
        'album_images', 
        'user_uploads', 
        'templates',
        'testing_data'
    ]
    print("--- 📂 Initializing Project Workspace ---")
    for directory in REQUIRED_DIRS:
        full_path = os.path.join(BASE_DIR, directory)
        os.makedirs(full_path, exist_ok=True)
        print(f"Created/Verified directory: {full_path}")
    if not os.path.exists(os.path.join(BASE_DIR, 'templates', 'index.html')):
        print("Note: Please ensure you manually add index.html, refinement.html, and results.html into the 'templates' folder.")
    if os.environ.get('CLEAN_DB', '').lower() in ('1', 'true', 'yes'):
        database_csv = os.path.join(BASE_DIR, 'face_embeddings_database.csv')
        if os.path.exists(database_csv):
            os.remove(database_csv)
            print("Cleaned old 'face_embeddings_database.csv'.")
    print("\n✅ Setup Complete. Workspace is ready!")

if __name__ == '__main__':
    setup_directories()

# album_processor.py

from pathlib import Path
from ml_core import build_face_database 

BASE_DIR = Path(__file__).resolve().parent
ALBUM_FOLDER = BASE_DIR / 'album_images'
DATABASE_CSV = BASE_DIR / 'face_embeddings_database.csv'


def automate_album_processing(drive_link: str, album_id: str):
    print(f"\n--- STARTING AUTOMATED PIPELINE for Album ID: {album_id} ---")
    print(f"Album folder: {ALBUM_FOLDER}")
    print(f"Database CSV: {DATABASE_CSV}")
    
    # Check if folder exists
    if not ALBUM_FOLDER.exists():
        print(f"❌ ERROR: Album folder not found at {ALBUM_FOLDER}")
        return False
    
    # Check how many images are in the folder
    image_count = len(list(ALBUM_FOLDER.glob('*.jpg'))) + \
                  len(list(ALBUM_FOLDER.glob('*.jpeg'))) + \
                  len(list(ALBUM_FOLDER.glob('*.png')))
    
    if image_count == 0:
        print(f"❌ ERROR: No images found in {ALBUM_FOLDER}")
        print("Please add .jpg, .jpeg, or .png files to the album_images folder.")
        return False
    
    print(f"✓ Found {image_count} images in album folder")
    print(f"1. Processing images from: {ALBUM_FOLDER}...")
    print("2. Generating face embeddings and building database...")
    build_face_database(str(ALBUM_FOLDER), str(DATABASE_CSV))
    print("3. Database generation COMPLETE. Album is ready for shortlisting.")
    return True


if __name__ == '__main__':
    print("\n" + "="*60)
    print("Face Recognition Database Builder")
    print("="*60)
    success = automate_album_processing('LOCAL_ALBUM', 'LOCAL_BUILD')
    if success:
        print("\n✅ SUCCESS! Database ready. You can now run app.py")
    else:
        print("\n❌ FAILED! Check the errors above and try again.")
    print("="*60 + "\n")

# ml_core.py

import pandas as pd
import os
import glob
from typing import List, Dict, Any

try:
    import face_recognition
except Exception:
    face_recognition = None


def generate_face_embeddings(image_path: str) -> List[Dict[str, Any]]:
    if face_recognition is None:
        print("Error: face_recognition is not installed. Install project requirements first.")
        return []
        
    try:
        from PIL import Image, ImageOps
        import numpy as np
        
        pil_img = Image.open(image_path).convert("RGB")
        try:
            pil_img = ImageOps.exif_transpose(pil_img)
        except Exception as exif_e:
            pass # fallback to original pil_img if exif_transpose fails
            
        image = np.array(pil_img)
    except Exception as e:
        print(f"Error loading image {image_path}: {e}")
        return []
        
    face_locations = face_recognition.face_locations(image, number_of_times_to_upsample=1)
    
    # Fallback for 0 faces: try upsample=2 (finds smaller faces)
    if not face_locations:
        print(f"\n  [info] 0 faces initially detected in {os.path.basename(image_path)}, retrying with upsample=2...", end="")
        face_locations = face_recognition.face_locations(image, number_of_times_to_upsample=2)
        
    face_encodings = face_recognition.face_encodings(image, face_locations)
    results = []
    
    for location, encoding in zip(face_locations, face_encodings):
        top, right, bottom, left = location
        width = right - left
        height = bottom - top
        
        # Filter very small phantom boxes
        if width < 30 or height < 30:
            print(f"\n  [warn] Ignored tiny face boundary ({width}x{height}) in {os.path.basename(image_path)}", end="")
            continue
            
        results.append({
            "image_path": image_path,
            "face_location": str(location), 
            "embedding": encoding.tolist() 
        })
    return results


def build_face_database(image_directory: str, output_csv: str) -> pd.DataFrame:
    image_files = []
    for ext in ['*.jpg', '*.jpeg', '*.png']:
        image_files.extend(glob.glob(os.path.join(image_directory, ext)))
    if not image_files:
        print("No images found! Database will be empty.")
        return pd.DataFrame()
    
    print(f"\n📸 Found {len(image_files)} images. Starting face detection...\n")
    all_face_data = []
    for idx, image_file in enumerate(image_files, 1):
        print(f"[{idx}/{len(image_files)}] Processing: {os.path.basename(image_file)}...", end=" ", flush=True)
        face_data = generate_face_embeddings(image_file)
        all_face_data.extend(face_data)
        print(f"✓ Found {len(face_data)} face(s)")
    
    df = pd.DataFrame(all_face_data)
    if not df.empty:
        df.to_csv(output_csv, index=False)
        print(f"\n✅ Database saved to {output_csv}. Total faces: {len(df)}")
    else:
        print(f"\n❌ No faces detected in any images.")
    return df

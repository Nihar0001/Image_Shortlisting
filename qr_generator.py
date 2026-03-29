# qr_generator.py

import qrcode
from PIL import Image
import os

ALBUM_ACCESS_URL = os.environ.get('ALBUM_ACCESS_URL', 'http://127.0.0.1:5001/')
OUTPUT_QR_CODE_FILE = os.environ.get('OUTPUT_QR_CODE_FILE', 'event_access_qr_code.png')
LOGO_PATH = os.environ.get('QR_LOGO_PATH', 'logo.png')

try:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
except Exception:
    BASE_DIR = '.'
OUTPUT_QR_CODE_FILE = os.path.join(BASE_DIR, OUTPUT_QR_CODE_FILE)
LOGO_PATH = os.path.join(BASE_DIR, LOGO_PATH)


def generate_styled_qr_code(url: str, filename: str, logo_path: str = None):
    print(f"Generating QR code for URL: {url}")
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H, 
        box_size=12,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white").convert('RGB')
    if logo_path and os.path.exists(logo_path):
        try:
            logo = Image.open(logo_path).convert("RGB")
            basewidth = int(img.size[0] / 4) 
            wpercent = (basewidth / float(logo.size[0]))
            hsize = int((float(logo.size[1]) * float(wpercent)))
            logo = logo.resize((basewidth, hsize), Image.Resampling.LANCZOS)
            pos = ((img.size[0] - logo.size[0]) // 2, (img.size[1] - logo.size[1]) // 2)
            img.paste(logo, pos)
            print("Successfully embedded logo into QR code.")
        except Exception as e:
            print(f"Warning: Could not embed logo. Error: {e}")
    img.save(filename)
    print(f"SUCCESS: QR Code saved as {filename}")


if __name__ == '__main__':
    generate_styled_qr_code(ALBUM_ACCESS_URL, OUTPUT_QR_CODE_FILE, LOGO_PATH)

"""Generate a QR code with your logo in the middle.

Setup (once):   pip install "qrcode[pil]"
Usage:          python make_qr.py https://USERNAME.github.io/shop-payments/ logo.png
Output:         qr.png  (print it at least 4 x 4 cm, bigger is better at a counter)
"""
import sys
import qrcode
from PIL import Image, ImageDraw

url = sys.argv[1] if len(sys.argv) > 1 else "https://USERNAME.github.io/shop-payments/"
logo_path = sys.argv[2] if len(sys.argv) > 2 else "logo.png"
color = "#0b2a3a"  # dark colour for the dots; keep it dark on a light background

# ERROR_CORRECT_H lets ~30% of the code be covered and it still scans; that's what makes room for a logo.
qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=20, border=4)
qr.add_data(url)
qr.make(fit=True)
img = qr.make_image(fill_color=color, back_color="white").convert("RGB")

try:
    logo = Image.open(logo_path).convert("RGBA")
except FileNotFoundError:
    print(f"No {logo_path} found, saving a plain QR code.")
else:
    W = img.size[0]
    # Square logos: ~22% of the width. Wide logos may be wider (up to 38%) because they are short,
    # so the area they cover stays small. Keep the covered area well under ~10% of the code.
    max_w = int(W * (0.38 if logo.width > logo.height * 1.5 else 0.22))
    logo.thumbnail((max_w, int(W * 0.22)), Image.LANCZOS)
    pad = int(min(logo.size) * 0.15)
    bw, bh = logo.width + pad * 2, logo.height + pad * 2
    # white rounded plate behind the logo so it stays readable
    plate = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    ImageDraw.Draw(plate).rounded_rectangle((0, 0, bw - 1, bh - 1), radius=min(bw, bh) // 4, fill="white")
    plate.paste(logo, ((bw - logo.width) // 2, (bh - logo.height) // 2), logo)
    img.paste(plate, ((W - bw) // 2, (W - bh) // 2), plate)

img.save("qr.png")
print("Saved qr.png for", url)

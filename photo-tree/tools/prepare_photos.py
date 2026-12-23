"""Prepare a folder of photos for the tree.

Shrinks each photo, removes its metadata, encrypts it and prints the key that
goes after the "#" in the link. The original photos are never changed.

    pip install pillow pillow-heif cryptography
    python prepare_photos.py PHOTO_FOLDER TREE_FOLDER [--title "..."] [--dedication "..."]
"""
import argparse
import base64
import io
import json
import os
import re
from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from PIL import Image, ImageOps

try:
    import pillow_heif
    pillow_heif.register_heif_opener()  # iPhone photos
except ImportError:
    pass

PHOTO_TYPES = {".jpg", ".jpeg", ".png", ".heic", ".webp"}
EXIF_FOLDER, DATE_TAKEN = 0x8769, 36867


def load_photo(path, max_side):
    """Return the shrunk photo as JPEG bytes and its date taken ('' if unknown)."""
    with Image.open(path) as original:
        taken = str(original.getexif().get_ifd(EXIF_FOLDER).get(DATE_TAKEN, ""))
        photo = ImageOps.exif_transpose(original).convert("RGB")
    photo.thumbnail((max_side, max_side), Image.LANCZOS)
    clean = Image.new("RGB", photo.size)  # a new image carries no metadata
    clean.paste(photo)
    out = io.BytesIO()
    clean.save(out, "JPEG", quality=82)
    date = re.match(r"(\d{4}):(\d\d):(\d\d)", taken)
    return out.getvalue(), "-".join(date.groups()) if date else ""


def main():
    parser = argparse.ArgumentParser(description="Encrypt photos for the Christmas tree.")
    parser.add_argument("source", type=Path, help="folder with your photos")
    parser.add_argument("tree", type=Path, help="folder that holds the tree's index.html")
    parser.add_argument("--title", help="title, romantic tree only")
    parser.add_argument("--dedication", help="line under the title, romantic tree only")
    parser.add_argument("--key", help="reuse an earlier key so that the link stays the same")
    parser.add_argument("--max-side", type=int, default=1280, help="longest side in pixels")
    args = parser.parse_args()

    if not (args.tree / "index.html").is_file():
        parser.error(f"{args.tree} has no index.html")
    files = sorted(p for p in args.source.iterdir() if p.suffix.lower() in PHOTO_TYPES)
    if not files:
        parser.error(f"no photos found in {args.source}")

    key = base64.urlsafe_b64decode(args.key + "==") if args.key else AESGCM.generate_key(128)
    cipher = AESGCM(key)
    out = args.tree / "photos"
    out.mkdir(exist_ok=True)
    for old in out.glob("*.bin"):
        old.unlink()

    def save(name, data):
        nonce = os.urandom(12)
        (out / name).write_bytes(nonce + cipher.encrypt(nonce, data, None))

    dates = []
    for path in files:
        try:
            data, date = load_photo(path, args.max_side)
        except Exception as error:
            print(f"Skipped {path.name}: {error}")
            continue
        dates.append(date)
        save(f"{len(dates)}.bin", data)

    save("dates.bin", json.dumps(dates).encode())
    if args.title or args.dedication:
        words = {"title": args.title or "Merry Christmas", "dedication": args.dedication or ""}
        save("words.bin", json.dumps(words).encode())
    (out / "count.json").write_text(json.dumps(len(dates)))

    print(f"{len(dates)} photos ready, {sum(map(bool, dates))} with a date.")
    print("Add this to the end of the tree's address:")
    print("#" + base64.urlsafe_b64encode(key).decode().rstrip("="))


if __name__ == "__main__":
    main()

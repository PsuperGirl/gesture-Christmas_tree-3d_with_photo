# Photo tree: one link with your pictures already on it

A new version of the gesture-controlled tree. People open one link and see your photos on the tree. Only someone with the full link can see the photos.

| Tree | File |
| --- | --- |
| Gold tree, with the MS/MS spectrum of the peptide MERRYCHRISTMAS under the title | `index.html` |
| Romantic tree with hearts, a title and a dedication | `romantic/index.html` |

No photos are included here. Without photos the trees still open, and visitors can add their own.

## What is new

- Photos load from the link, encrypted. The key is the part after `#`, which browsers do not send to the server.
- The date each photo was taken is shown at the top of the photo.
- Visitors can add their own photos, which stay in their browser.
- Hand control starts only when someone turns it on. Gestures are recognised more reliably.
- Much lighter on the graphics chip, and a clear message instead of an endless loading screen.
- Three.js and the hand-tracking code are in `lib/`. The original page's visitor tracking is removed. Hand control still downloads its model from Google, and the title font comes from Google Fonts.

## Put your own photos on it

You need Python 3.

```bash
pip install pillow pillow-heif cryptography
cd photo-tree
python tools/prepare_photos.py /path/to/your/photos .
```

For the romantic tree:

```bash
python tools/prepare_photos.py /path/to/your/photos romantic --title "Merry Christmas" --dedication "With love"
```

The script prints a key such as `#AbC...`. **Keep it private and do not upload it here.** Use `--key` with the same key to update the photos later without changing the link.

## Try it on your computer

```bash
python -m http.server 8000
```

Run this in `photo-tree`, then open `http://localhost:8000/#YOUR_KEY` or `http://localhost:8000/romantic/#YOUR_KEY`.

## Share it

Upload the contents of `photo-tree`, including the encrypted `photos` folders, to any web host with https, such as GitHub Pages. Send people the address with `#YOUR_KEY` at the end. Anyone who has the full link can see the photos and pass it on.

## The spectrum

The peaks are the calculated singly charged b ions (gold) and y ions (red) of the unmodified peptide MERRYCHRISTMAS, [M+H]⁺ 1740.81. The peak heights are decorative.

## Licences

The tree is based on [the original by electronicminer](https://github.com/electronicminer/gesture-Christmas_tree-3d_with_photo) (MIT, see `LICENSE` in the main folder). Three.js is MIT (`lib/three-LICENSE.txt`). MediaPipe Tasks Vision is Apache 2.0.

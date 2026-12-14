"""Turns a short video of you into the frames + masks the final scene of the universe uses.

Usage:  python3 tools/character.py my-video.mp4 [--crop W:H:X:Y] [--seconds 8] [--out work/character]

Tips for the video: 5 to 8 seconds, one person, a simple movement (wave, smile, nod) that ends in the same
pose it starts, so the loop has no jump. No video? Animate a photo with any image-to-video tool first.

Needs ffmpeg. Masks (cutting you out of the background, hair included) use, in this order:
  1. macOS Vision (tools/mask_vision.swift), on a Mac with Xcode command line tools;
  2. rembg (pip install rembg onnxruntime), anywhere else."""
import argparse, os, platform, shutil, subprocess, sys

ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("--crop", help="ffmpeg crop W:H:X:Y, to frame the person (optional)")
ap.add_argument("--seconds", type=float, default=8)
ap.add_argument("--fps", type=int, default=10)
ap.add_argument("--out", default="work/character")
a = ap.parse_args()

if not shutil.which("ffmpeg"): sys.exit("ffmpeg not found: install it first (brew install ffmpeg / apt install ffmpeg)")
fdir, mdir = os.path.join(a.out, "frames"), os.path.join(a.out, "masks")
for d in (fdir, mdir):
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        if f.endswith(".png"): os.remove(os.path.join(d, f))
vf = f"fps={a.fps}" + (f",crop={a.crop}" if a.crop else "")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-t", str(a.seconds), "-i", a.video, "-vf", vf, os.path.join(fdir, "%03d.png")], check=True)
n = len([f for f in os.listdir(fdir) if f.endswith(".png")])
print(f"{n} frames in {fdir}")

swift = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mask_vision.swift")
if platform.system() == "Darwin" and shutil.which("swift"):
    subprocess.run(["swift", swift, fdir, mdir], check=True)
else:
    try:
        from rembg import remove, new_session
        from PIL import Image
    except ImportError:
        sys.exit("To cut the person out of the background install rembg: pip install rembg onnxruntime")
    session = new_session("u2net_human_seg")
    for f in sorted(os.listdir(fdir)):
        if f.endswith(".png"):
            remove(Image.open(os.path.join(fdir, f)), session=session, only_mask=True).save(os.path.join(mdir, f))
print(f"masks in {mdir}. Now run: python3 tools/universe.py")

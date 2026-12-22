# Winsberg Christmas Week Reel

A 21-second vertical reel (1080x1920, 60 fps) about a construction site, made by chatting with Claude in Claude Code. Claude wrote Python scripts that draw every frame, and FFmpeg turned the frames into a video with music.

## Source material

- One site photo (1024x768)
- One phone video, a slow pan across the site (464x832, 60 fps)
- One rock music track
- The company logo

These files are **not included**, because they are private or licensed.

## How it was made

1. Claude looked at the photo and video, and found the beats in the music (`scripts/beat.py`).
2. The first versions used fast cuts on the beat, with captions behind the crane.
3. After feedback, the captions moved to the front, yellow became red (`#FF2222`), and the cuts were replaced by one continuous pan with soft fades.
4. Claude tested extra stabilization, measured that it made the pan shakier, and kept the original footage.
5. A cover image was designed, then used as the opening of the reel.

The requests are in [PROMPTS.md](PROMPTS.md).

## Files

| File | What it does |
|---|---|
| `scripts/beat.py` | Finds the tempo and beats of the music |
| `scripts/reel3.py` | Draws the main reel: color, captions, snow, fades, logo ending |
| `scripts/cover.py` | Makes the cover image |
| `scripts/intro.py` | Renders the first 250 frames, opening with the cover |

No custom skills were used.

## Run it with your own files

You need Windows (for the Georgia and Segoe UI Black fonts), Python and FFmpeg. Put `photo.jpg`, `clip.mp4`, `logo.png` (transparent background) and `music.mp3` in an `assets` folder. The code expects a 464x832 clip about 16 seconds long and a 1024x768 photo.

```
pip install -r requirements.txt
cd scripts
ffmpeg -i ../assets/clip.mp4 -an -vf fps=60 -pix_fmt bgr24 -f rawvideo src.raw
python cover.py
python reel3.py full 0 1272 full.mp4
python intro.py
ffmpeg -i intro.mp4 -c copy -bsf:v h264_mp4toannexb head.ts
ffmpeg -ss 4.17 -i full.mp4 -c copy -bsf:v h264_mp4toannexb tail.ts
ffmpeg -i "concat:head.ts|tail.ts" -ss 3.55 -i ../assets/music.mp3 -map 0:v -map 1:a -t 21.2 -c:v copy -af "loudnorm=I=-14:TP=-1.5,afade=t=out:st=19.4:d=1.8" -c:a aac reel.mp4
```

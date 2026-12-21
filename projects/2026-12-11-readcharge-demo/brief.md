# Vorlagen-Demo READCHARGE
Test der Remotion-Vorlage „readcharge“ mit synthetischem Hintergrund (kein echtes Buch): Ladebalken, Kicker, Serif-Hook mit Unterstreichung, Untertitel (handgesetzt in words.json), Serif-Titel, Papier-Endcard, Sound-Logo.

Hintergründe neu erzeugen (nicht im Git):
```
ffmpeg -f lavfi -i "gradients=s=1080x1920:d=6:speed=0.015:c0=0x05080c:c1=0x0f2a22:c2=0x0a0f14,noise=alls=6:allf=t,vignette,format=yuv420p" -f lavfi -i anullsrc=r=48000:cl=stereo -t 6 -c:v libx264 -c:a aac input/raw/rc-demo-a.mp4
ffmpeg -f lavfi -i "gradients=s=1080x1920:d=6:speed=0.02:c0=0x0c0606:c1=0x3a1010:c2=0x07090c,noise=alls=6:allf=t,vignette,format=yuv420p" -f lavfi -i anullsrc=r=48000:cl=stereo -t 6 -c:v libx264 -c:a aac input/raw/rc-demo-b.mp4
python3 scripts/soundkit.py bed --len 13 --drop 5.2 --bpm 96 --out assets/music/rc-demo-bed.wav
```

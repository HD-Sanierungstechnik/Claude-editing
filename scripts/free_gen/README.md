# Kostenloser KI-Weg (Stand 14.12.2026)

Für Animationsfilm-Shots ohne Kosten:
1. **Keyframes:** Pollinations (`POLLINATIONS_API_KEY`, gratis), Modell `black-forest-labs/flux.1-kontext-pro`
   (nicht `paid_only`, nimmt ein Referenzbild: Charakterbogen in jedem Shot mitgeben).
2. **Bewegung:** Kaggle (`KAGGLE_API_TOKEN`, gratis, ca. 30 GPU-Std./Woche, T4 16 GB), `kaggle_wan/wan_i2v.py`
   mit Wan 2.2 TI2V-5B. Keyframes als privater Kaggle-Datensatz hochladen, Kernel pushen, Output laden.
3. Reserve: Hugging Face (`HF_TOKEN`, gratis, 5 GPU-Min./Tag auf ZeroGPU-Spaces).

Geprüft: diese Cloud-Umgebung hat keine GPU; Pollinations ohne Schlüssel liefert nur `sana` mit Wasserzeichen;
anonymes ZeroGPU-Kontingent ist erschöpft. Kling/Flow-Gratistarife: Wasserzeichen bzw. keine Werbenutzung.

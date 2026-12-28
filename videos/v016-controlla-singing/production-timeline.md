# v016 — Controlla (Tera Kòrá): lip-sync music Short

Asian Girls Style · 9:16 · **28.1 s (843 frames)** · 1080×1920 · 30 fps · H.264 / AAC 48 kHz

## Files

- **Export:** `exports/v016-controlla.mp4`. Exported from the live FilmCraft app with the "YouTube Shorts 1080×1920" preset.
- **Project:** `v016-controlla.fcproj`, sequence "Controlla 9x16".
- **Spec:** `spec.json`. Every shot's source time and speed is in it.
- **QC:** `exports/v016-controlla.qc.json` and `exports/v016-controlla.contact.jpg`.
- **Vocal stem:** `audio/stems/htdemucs/song-0-34/vocals.wav`. It was made with Demucs (`htdemucs`, run locally in `~/.venvs/demucs`) and is used only for timing.
- **Source clips:** copied from `videos/v015-subscribers-hack/lipsing/`. The originals are untouched.

## Audio

- The song plays from **2.12 s to 30.22 s** of `Controlla - Tera Kòrá.mp3`. It starts on a downbeat and ends on "féséy brap **now**".
- It is the only audio, normalised to −14 LUFS. All Veo audio is muted.
- A check of the export confirmed the song starts at 2.12 s, so the lip-sync offsets carry through to the export.

## How the lip-sync was aligned

1. Demucs separated the vocal. The vocal timeline shows:
   - **Intro:** instrumental only for the first 5.3 s, then shouts at 5.38 (Madrass), 6.78 (Freezy deh), 8.67 (Ladies) and 10.48 s (Yuh ready?).
   - **Bad songs / turn around:** "Bad songs" at 12.43 s, "Turn around gyal / turn around" at 13.15–15.0 s.
   - **Chorus:** from 15.16 s.
2. Each Veo clip's own a cappella singing was split into bursts. Each sung phrase was then matched to the song's phrase onset.
3. Each singing shot starts on its phrase. Veo sang some chorus lines 1.2–1.4× slower than the record, so those shots are kept short and played at 1.2–1.35×.
4. Lines that Veo sang far too slowly, or never sang, play over dance cutaways:
   - "Di way you does"
   - "Féséy brap on di anaconda"
   - "carnival di club or a bar"
   - "féséy brap now"

## Shots

Song time = video time + 2.12 s.

| Video time | Song line | Clip (source time) |
|---|---|---|
| 0.00–3.27 | (instrumental) | Dance cutaways: red dress in heels, red dress in sneakers |
| 3.27–4.57 | **Madrass** | hype, close-up (0.00), with a punch-in |
| 4.57–5.47 | **Freezy deh** | hype (2.69) |
| 5.47–6.47 | (gap) | dance (doctor 4.6) |
| 6.47–7.33 | **Ladies** | hype (4.74), with a punch-in |
| 7.33–8.27 | (gap) | dance (dance1 2.2) |
| 8.27–9.37 | **Yuh ready?** | hype (5.78), with a punch-in |
| 9.37–10.27 | (gap) | dance (doctor 0.5) |
| 10.27–10.97 | **Bad songs** | shirt (0.11), at **1.8×**: Veo stretched it to 1.10 s against 0.59 s in the song |
| 10.97–12.97 | **Turn around gyal / turn around** | shirt, face (1.77), both phrases within ±0.07 s |
| 12.97–14.83 | **I wonder if you have controlla, uh** | shirt (4.26), at 1.2× |
| 14.83–15.67 | Di way you does… | dance (dance1 5.6) |
| 15.67–16.87 | **…control bumpa, uh** | nurse, close (4.00), at 1.35×, with a punch-in |
| 16.87–18.63 | **Whine down, come down anlé sa, uh** | nurse (5.45), at 1.2× |
| 18.63–20.63 | Féséy brap on di anaconda | dance ×2 |
| 20.63–21.33 | **Coulda, coulda** | hat (0.43), at 1.15× |
| 21.33–21.97 | carnival di club or a bar | dance (doctor 6.2) |
| 21.97–24.17 | **I want to see you control bumpa, uh** | hat, wide (3.65), at **1.23×**, anchored on "I" and "uh" |
| 24.17–25.87 | **Whine down, come down** | hat, close (5.88), at **1.17×**, anchored on "whine" |
| 25.87–28.10 | anlé sa, uh, féséy brap, uh, féséy brap **now** | dance ×3, ending on the freeze pose |

**Outfits:** there are six looks (blue cami, blue shirt, red nurse, green hat, and two red dresses). The cuts switch between them on the beat, music-video style.

**Burned-in captions:**
- In `1.Woman_hyping_up…` (at source y≈800 and y≈1200), they are framed out with a 270% close-up.
- In `i wanda…` (source y ≥ 1120), they are framed out with 200% and 250% framings.
- The contact sheet shows no text.

**Not used:** `2.bad-songs-has-veo-logo!!.mp4` (veo3ai.io watermark, plus a green outfit that morphs).

## QC

PASS: 11 checks pass, 0 warn, 0 fail.

| Check | Result |
|---|---|
| Loudness | −14.0 LUFS integrated |
| True peak | −2.7 dBTP |
| Duration | 843 frames, matching the plan |
| Black frames | none |
| Silence | none |

## Needs a human eye

- **Lip-sync quality:** watch at full size.
  - The shouts and the kuda-kuda take should be tight.
  - The sped-up chorus shots (1.2–1.35×) are close but not exact on every syllable, because Veo's rhythm inside each line differs from the singer's.
- **Hype close-ups:** they are tight (forehead to chin), so the burned-in captions stay hidden.
- **Music licence:** commercial track. Expect a Content ID claim on YouTube; on TikTok and Reels, add the official sound in-app.

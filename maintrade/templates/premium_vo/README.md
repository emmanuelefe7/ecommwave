# MainTrade "Premium voice-over" Reel template

Reference video: maintrade/MainTrade_PremiumCrewneck_VO.mp4 (1080x1920, 15.5 s, 30 fps).

Recipe:
1. Product: real store photo (products.json featured_image), upscale x2 Lanczos, cut out with rembg isnet-general-use -> crew.png. Keep display <= ~1.5x source px.
2. Voice-over (ElevenLabs eleven_v4, voice "Michael - Confident Sales & Ad Voice" vqsi8NGrSzmn3UaBte0T), ~33 words, hook first:
   "Stop scrolling. <one line benefit>. The <product name>, in <colour>. <three words>. Strong. Proud. Free. Get yours at maintrade apparel dot C A."
   Trim silences, detect phrase starts with silencedetect, sync visuals to those times.
3. Music: ElevenLabs eleven_music_v2_5, instrumental, 16 s, dark luxury / premium ad bed (change genre each time).
4. Visual beats (make_video.py): STOP SCROLLING slam + flash -> benefit lines over floating product + light sweep -> pedestal hero with name + price tag -> PRODUCT VIEW (full view + 3 detail tiles: print, cuff, collar) -> STRONG./PROUD./FREE. slams with zoom punches -> end card (product, GET YOURS button, website, price, @ANDYDEMAN59).
5. Mix (ffmpeg): VO chain highpass 90, EQ -2.5 dB @250, +3.5 dB @3.5k, +2 dB shelf @10k, deesser, compressor 4:1 +6 dB makeup, light echo, volume 1.6; music volume 0.22 + sidechain ducking (threshold 0.02 ratio 10); loudnorm I=-14 TP=-1.

## Owner rules added 2026-12-02
- NO sparkle / star / glint icons or anything resembling an AI-tool watermark (the 4-point sparkle looked like the Gemini logo). Never copy marks or watermarks from reference videos.
- EVERY video needs a NEW script: new hook, new benefit lines, new structure. Do not reuse "Stop scrolling", "built for the ones who dig deeper", "Strong. Proud. Free." or any line used in the last 14 days — check maintrade/COPY_LOG.md and append this video's hook, script and caption first line to it.

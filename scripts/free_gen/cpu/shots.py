import json
STYLE=("Cinematic still from a premium 3D animated feature film, stylized semi-realistic characters with natural adult proportions, "
       "expressive realistic eyes, soft subsurface scattering skin, detailed individual hair strands, physically based materials, "
       "film lighting with volumetric haze, shallow depth of field, anamorphic 35mm lens, subtle film grain, rich detailed environment. ")
LEO=("Leo, a 28-year-old man with warm olive skin, short dark brown slightly wavy hair, light stubble, dark brown eyes, strong defined eyebrows, "
     "wearing a navy blue crew-neck knit sweater over a white t-shirt and a slim silver wristwatch on his left wrist")
LOFT="a city loft apartment with a tall black steel-framed window overlooking a night skyline, a wooden desk, a brass desk lamp"
NOTXT=" No text, no letters, no numbers, no logos, no watermark."
S=[
 ("s01","Extreme macro close-up of a white ivory roulette ball racing along the polished dark wooden track of a roulette wheel, red and black pockets blurred, dark casino, a single hard top light, glossy reflections, motion blur.",
        "The roulette ball races and bounces across the spinning pockets, fast camera tracking, motion blur, the wheel spins."),
 ("s02","Extreme close-up of a dark trading screen: a single glowing white point of light at the tip of a jagged red and green price line, deep black background, soft bloom, bokeh.",
        "The glowing point jerks up and down violently as the price line draws itself, red and green flicker, slow push-in."),
 ("s03",f"Close-up portrait of {LEO}, at 2 AM in a dark apartment, his face lit only by red and cold blue computer monitor light from below, eyes wide and anxious, jaw tense, a sheen of sweat.",
        "His eyes dart quickly left and right following the screen, he swallows nervously, breathing faster, red light flickers on his face, very slow push-in."),
 ("s04",f"Over-the-shoulder shot from behind {LEO} sitting in front of three glowing monitors full of chaotic red and green candlestick charts at night in {LOFT}, a smartphone on the desk lighting up, rain on the window.",
        "Charts flicker red and green, the smartphone lights up, he leans forward toward the screens, subtle handheld camera shake, rain runs down the window."),
 ("s05","Extreme close-up of a man's right hand gripping a black computer mouse, index finger pressing down hard, navy knit sweater cuff, harsh red monitor glow on the hand, dark desk.",
        "The finger clicks the mouse hard, red light flashes and pulses over the hand, the hand freezes, tense."),
 ("s06",f"Wide shot of {LOFT} at night, {LEO} small in the frame sitting at his desk with his face buried in his hands, three monitors glowing red, a huge rain-covered window with a blurred city skyline behind him, lonely atmosphere, deep shadows.",
        "Slow dolly backward, rain streams down the window, the monitor light pulses, the man stays still with his head in his hands."),
 ("s07",f"{LEO} standing at the tall window of his dark loft at night, seen in three-quarter profile, looking up; above the city skyline one single bright star shines through a break in the clouds; cool deep blue moonlight on his calm, thoughtful face.",
        "He slowly lifts his head and looks up at the bright star, the clouds slowly drift apart around the star, gentle push-in, calm."),
 ("s08",f"{LEO} sitting at a wooden desk at night, a brass desk lamp casting warm golden light over him and an open dark leather notebook, the tall window behind him deep blue with soft city lights, focused quiet determination.",
        "He opens the leather notebook and smooths the page with his hand, warm lamp light glows, dust floats in the light, gentle push-in."),
 ("s09","Close-up of a single calm computer monitor showing one clean candlestick chart with a smooth upward trend line, warm desk lamp light reflecting softly on the screen edge, a man's hand with a silver wristwatch holding a stylus near the screen, shallow depth of field.",
        "The hand slowly and precisely draws a straight trend line with the stylus, the camera slides sideways, very calm."),
 ("s10","Top-down shot of an open dark leather notebook on a wooden desk with neat illegible handwritten notes, a man's hand with a silver wristwatch writing with a black fountain pen, a coffee cup and a ruler beside it, warm golden lamp light.",
        "The pen writes steadily across the page, the camera rotates very slowly above the desk, warm light."),
 ("s11",f"{LEO} sitting calmly in front of one single monitor at dawn, golden sunrise light flooding through the tall window behind him, dust particles in the light beams, relaxed shoulders, hands resting still on the desk, a faint confident smile.",
        "He takes a slow deep breath and exhales, relaxed, sunlight grows warmer, slow camera orbit around him, dust drifts in the light."),
 ("s12",f"{LEO} standing on a balcony at sunrise, seen from behind and slightly from the side, overlooking a city skyline in golden and pink morning light, one last fading star high in the pale sky, composed and free.",
        "The camera slowly cranes up from his shoulder toward the sky, warm sunrise light, his hair moves slightly in the breeze."),
]
jobs=[]; vids=[]
for sid,img,mot in S:
    for k,seed in enumerate([11,23]):
        jobs.append({"id":f"{sid}_{k}","prompt":STYLE+img+NOTXT,"out":f"/home/user/gen/kf/{sid}_{k}.png","seed":seed})
    vids.append({"id":sid,"prompt":STYLE+mot+" Smooth natural motion, consistent character."})
json.dump(jobs,open("/home/user/gen/kf_jobs.json","w"),indent=1)
json.dump(vids,open("/home/user/gen/motion.json","w"),indent=1)
print(len(jobs))

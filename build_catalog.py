#!/usr/bin/env python3
"""Build or extend the original MeraMann catalogue.

The first run writes one unique background and one unique quote per design.
Later runs, including the daily GitHub Action, append a fresh set and never
reuse a quote or a picture.

    python catalog/build_catalog.py --out <site-dir>
    python catalog/build_catalog.py --out <site-dir> --daily 4
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from backgrounds import SPECS, render
from q_en import QUOTES as EN
from q_hg import QUOTES as HG
from q_hi import QUOTES as HI
from q_kn import QUOTES as KN

HOST = "https://baranwaldevs.github.io/meramann-catalog"
PAGE = 20
IST = timezone(timedelta(hours=5, minutes=30))
AUTHORED = {"English": EN, "Hindi": HI, "Hinglish": HG, "Kannada": KN}

# Short original openings so a design added later does not start like one already published.
OPENERS = {
    "English": [
        "From the balcony,", "Before the second cup,", "At the blue gate,", "Under the neem,",
        "By the kitchen light,", "On the terrace step,", "After the first bus,", "Beside the tulsi,",
        "In the quiet lane,", "With the window up,", "Past the milk crate,", "Near the old well,",
        "At the courtyard tap,", "Under a warm bulb,", "From the rooftop,", "Before the inbox,",
        "By the temple bell,", "On the last step,", "After the rain smell,", "Beside the thermos,",
        "In the back room,", "With the fan turning,", "Past the flower stall,", "Near the school wall,",
        "At the tea stall,", "Under the clothesline,", "From the veranda,", "Before the meeting,",
        "By the river path,", "On the night bus,", "After the aarti,", "Beside the notebook,",
    ],
    "Hindi": [
        "बालकनी से,", "दूसरी चाय से पहले,", "नीले फाटक पर,", "नीम के नीचे,",
        "रसोई की रोशनी में,", "छत की सीढ़ी पर,", "पहली बस के बाद,", "तुलसी के पास,",
        "शांत गली में,", "खिड़की खुली रखकर,", "दूध की पेटी के आगे,", "पुराने कुएँ के पास,",
        "आँगन के नल पर,", "गर्म बल्ब के नीचे,", "छत से,", "इनबॉक्स से पहले,",
        "मंदिर की घंटी के पास,", "आख़िरी सीढ़ी पर,", "बारिश की महक के बाद,", "थरमस के पास,",
        "अंदर के कमरे में,", "पंखा चलते हुए,", "फूलों की रेहड़ी के आगे,", "स्कूल की दीवार के पास,",
        "चाय की दुकान पर,", "रस्सी पर कपड़ों के नीचे,", "बरामदे से,", "मीटिंग से पहले,",
        "नदी के रास्ते पर,", "रात की बस में,", "आरती के बाद,", "नोटबुक के पास,",
    ],
    "Hinglish": [
        "Balcony se,", "Doosri chai se pehle,", "Neele gate par,", "Neem ke neeche,",
        "Kitchen ki light mein,", "Chhat ki seedhi par,", "Pehli bus ke baad,", "Tulsi ke paas,",
        "Shaant gali mein,", "Khidki khol kar,", "Doodh ki peti ke aage,", "Purane kuen ke paas,",
        "Aangan ke nal par,", "Garam bulb ke neeche,", "Chhat se,", "Inbox se pehle,",
        "Mandir ki ghanti ke paas,", "Aakhri seedhi par,", "Baarish ki mehek ke baad,", "Thermos ke paas,",
        "Andar ke kamre mein,", "Pankha chalte hue,", "Phoolon ki rehdi ke aage,", "School ki deewar ke paas,",
        "Chai ki dukan par,", "Rasoi ki rassi ke neeche,", "Baramde se,", "Meeting se pehle,",
        "Nadi ke raste par,", "Raat ki bus mein,", "Aarti ke baad,", "Notebook ke paas,",
    ],
    "Kannada": [
        "ಬಾಲ್ಕನಿಯಿಂದ,", "ಎರಡನೇ ಚಹಾಕ್ಕೆ ಮುನ್ನ,", "ನೀಲಿ ಬಾಗಿಲ ಬಳಿ,", "ಬೇವಿನ ಕೆಳಗೆ,",
        "ಅಡುಗೆಮನೆಯ ಬೆಳಕಿನಲ್ಲಿ,", "ಮೆಟ್ಟಿಲ ಮೆಟ್ಟಿನಲ್ಲಿ,", "ಮೊದಲ ಬಸ್ ನಂತರ,", "ತುಳಸಿ ಬಳಿ,",
        "ಶಾಂತ ಹಾದಿಯಲ್ಲಿ,", "ಕಿಟಕಿ ತೆರೆದು,", "ಹಾಲಿನ ಪೆಟ್ಟಿಗೆ ಮುಂದೆ,", "ಹಳೆಯ ಬಾವಿ ಬಳಿ,",
        "ಅಂಗಳದ ನಲ್ಲಿಯಲ್ಲಿ,", "ಬೆಚ್ಚನೆಯ ದೀಪದ ಕೆಳಗೆ,", "ಮಾಳಿಗೆಯಿಂದ,", "ಇನ್‌ಬಾಕ್ಸ್‌ಗೆ ಮುನ್ನ,",
        "ದೇವಾಲಯದ ಗಂಟೆ ಬಳಿ,", "ಕೊನೆಯ ಮೆಟ್ಟಿಲಲ್ಲಿ,", "ಮಳೆ ವಾಸನೆಯ ನಂತರ,", "ಥರ್ಮಾಸ್ ಬಳಿ,",
        "ಒಳ ಕೋಣೆಯಲ್ಲಿ,", "ಫ್ಯಾನ್ ತಿರುಗುತ್ತ,", "ಹೂವಿನ ಬಂಡಿ ಮುಂದೆ,", "ಶಾಲೆಯ ಗೋಡೆ ಬಳಿ,",
        "ಚಹಾ ಅಂಗಡಿಯಲ್ಲಿ,", "ಬಟ್ಟೆ ಹಗ್ಗದ ಕೆಳಗೆ,", "ಬರಮಡೆಯಿಂದ,", "ಸಭೆಗೆ ಮುನ್ನ,",
        "ನದಿ ದಾರಿಯಲ್ಲಿ,", "ರಾತ್ರಿ ಬಸ್ಸಿನಲ್ಲಿ,", "ಆರತಿ ನಂತರ,", "ನೋಟ್‌ಬುಕ್ ಬಳಿ,",
    ],
}

# Second sentences for designs added after the authored set.
# Each one is a full clause so a new card does not open with an old line.
TAILS = {
    "English": [
        "Pass it to someone who woke up before you.",
        "Keep this where you will see it at noon.",
        "Say it once out loud before the day argues.",
        "Leave a light on for the person coming home.",
        "Write their name under it and send it.",
        "Let it be the first kind thing today.",
        "Hold it until the kettle boils.",
        "Share the plate and the thought together.",
        "Put it in the pocket you actually check.",
        "Offer it without asking for a better version.",
        "Send it before you talk yourself out of it.",
        "Keep the promise smaller than the feeling.",
        "Read it again when the afternoon sags.",
        "Give the extra one to a neighbour.",
        "Let the quiet part be the point.",
        "Take it as far as the doorway.",
        "Save the second reading for someone else.",
        "Do not edit the kindness out of it.",
        "Carry it into the next room.",
        "Leave it where the morning can find it.",
        "Say their name, then the rest.",
        "Keep one copy and give the other away.",
        "Let it finish the conversation you started.",
        "Trust the short version.",
    ],
    "Hindi": [
        "यह किसी अपने को भेज दीजिए जो आपसे पहले जागा।",
        "इसे वहाँ रखिए जहाँ दोपहर को नज़र पड़े।",
        "दिन बहस करे उससे पहले एक बार ज़ोर से कहिए।",
        "घर लौटने वाले के लिए एक बत्ती जलाए रखिए।",
        "उनका नाम लिख कर भेज दीजिए।",
        "आज की पहली दया यही होने दीजिए।",
        "केतली उबलने तक इसे थामे रहिए।",
        "थाली और यह बात साथ बाँटिए।",
        "उसी जेब में रखिए जिसे आप सच में देखते हैं।",
        "बेहतर रूप माँगे बिना इसे चढ़ा दीजिए।",
        "मन बदलने से पहले भेज दीजिए।",
        "वादे को एहसास से छोटा रखिए।",
        "दोपहर ढलने पर इसे फिर पढ़िए।",
        "अतिरिक्त वाला पड़ोसी को दे दीजिए।",
        "शांत हिस्सा ही असली बात है।",
        "इसे दरवाज़े तक ले जाइए।",
        "दूसरी पढ़ाई किसी और के लिए बचाइए।",
        "दया को संपादित मत कीजिए।",
        "इसे अगले कमरे तक ले जाइए।",
        "इसे वहाँ छोड़िए जहाँ सुबह इसे ढूँढ ले।",
        "पहले उनका नाम, फिर बाकी बात।",
        "एक प्रति रखिए, दूसरी दे दीजिए।",
        "जो बात शुरू की थी, इसे उसे खत्म करने दीजिए।",
        "छोटे रूप पर भरोसा कीजिए।",
    ],
    "Hinglish": [
        "Yeh unhe bhej dijiye jo aapse pehle jaage.",
        "Ise wahan rakhiye jahan dopahar ko nazar pade.",
        "Din behes kare usse pehle ek baar zor se kahiye.",
        "Ghar lauttne wale ke liye ek batti jalaye rakhiye.",
        "Unka naam likh kar bhej dijiye.",
        "Aaj ki pehli daya yahi hone dijiye.",
        "Kettle ubalne tak ise thaame rahiye.",
        "Plate aur yeh baat saath baantiye.",
        "Usi pocket mein rakhiye jise aap sach mein dekhte ho.",
        "Behtar version maange bina ise de dijiye.",
        "Mann badalne se pehle bhej dijiye.",
        "Vaade ko ehsaas se chhota rakhiye.",
        "Dopahar dhalne par ise phir padhiye.",
        "Extra wala padosi ko de dijiye.",
        "Shaant hissa hi asli baat hai.",
        "Ise darwaze tak le jaiye.",
        "Doosri reading kisi aur ke liye bachaiye.",
        "Daya ko edit mat kijiye.",
        "Ise agle kamre tak le jaiye.",
        "Ise wahan chhodiye jahan subah ise dhoond le.",
        "Pehle unka naam, phir baaki baat.",
        "Ek copy rakhiye, doosri de dijiye.",
        "Jo baat shuru ki thi, ise use khatm karne dijiye.",
        "Chhote roop par bharosa kijiye.",
    ],
    "Kannada": [
        "ನಿಮಗಿಂತ ಮೊದಲು ಎದ್ದವರಿಗೆ ಇದನ್ನು ಕಳುಹಿಸಿ.",
        "ಮಧ್ಯಾಹ್ನ ನೋಟ ಬೀಳುವಲ್ಲಿ ಇದನ್ನು ಇಡಿ.",
        "ದಿನ ವಾದಿಸುವ ಮುನ್ನ ಒಮ್ಮೆ ಜೋರಾಗಿ ಹೇಳಿ.",
        "ಮನೆಗೆ ಬರುವವರಿಗೆ ಒಂದು ದೀಪ ಉರಿಸಿಡಿ.",
        "ಅವರ ಹೆಸರು ಬರೆದು ಕಳುಹಿಸಿ.",
        "ಇಂದಿನ ಮೊದಲ ದಯೆ ಇದೇ ಆಗಲಿ.",
        "ಕೆಟಲಿ ಕುದಿಯುವವರೆಗೆ ಇದನ್ನು ಹಿಡಿದುಕೊಳ್ಳಿ.",
        "ತಟ್ಟೆಯನ್ನೂ ಈ ಮಾತನ್ನೂ ಜೊತೆಗೆ ಹಂಚಿ.",
        "ನೀವು ನಿಜವಾಗಿ ನೋಡುವ ಜೇಬಿನಲ್ಲೇ ಇಡಿ.",
        "ಉತ್ತಮ ರೂಪ ಕೇಳದೆ ಇದನ್ನು ಕೊಡಿ.",
        "ಮನಸ್ಸು ಬದಲಾಗುವ ಮುನ್ನ ಕಳುಹಿಸಿ.",
        "ವಾಗ್ದಾನವನ್ನು ಭಾವಕ್ಕಿಂತ ಚಿಕ್ಕದಾಗಿ ಇಡಿ.",
        "ಮಧ್ಯಾಹ್ನ ಬಾಗುವಾಗ ಇದನ್ನು ಮತ್ತೆ ಓದಿ.",
        "ಹೆಚ್ಚುವರಿಯನ್ನು ನೆರೆಯವರಿಗೆ ಕೊಡಿ.",
        "ಶಾಂತ ಭಾಗವೇ ನಿಜವಾದ ಮಾತು.",
        "ಇದನ್ನು ಬಾಗಿಲವರೆಗೆ ತೆಗೆದುಕೊಂಡು ಹೋಗಿ.",
        "ಎರಡನೇ ಓದು ಇನ್ನೊಬ್ಬರಿಗೆ ಉಳಿಸಿ.",
        "ದಯೆಯನ್ನು ಸಂಪಾದಿಸಬೇಡಿ.",
        "ಇದನ್ನು ಮುಂದಿನ ಕೋಣೆಗೆ ತೆಗೆದುಕೊಂಡು ಹೋಗಿ.",
        "ಬೆಳಿಗ್ಗೆ ಹುಡುಕುವಲ್ಲಿ ಇದನ್ನು ಬಿಡಿ.",
        "ಮೊದಲು ಅವರ ಹೆಸರು, ನಂತರ ಉಳಿದ ಮಾತು.",
        "ಒಂದು ಪ್ರತಿ ಇಡಿ, ಇನ್ನೊಂದನ್ನು ಕೊಡಿ.",
        "ನೀವು ಶುರು ಮಾಡಿದ ಮಾತನ್ನು ಇದು ಮುಗಿಸಲಿ.",
        "ಚಿಕ್ಕ ರೂಪವನ್ನು ನಂಬಿ.",
    ],
}


def today() -> str:
    return datetime.now(IST).date().isoformat()


def authored_count(category: str) -> int:
    counts = {len(table[category]) for table in AUTHORED.values()}
    if len(counts) != 1:
        raise SystemExit(f"{category} quote counts differ across languages: {counts}")
    return counts.pop()


def quote_for(category: str, language: str, index: int) -> str:
    base = AUTHORED[language][category]
    if index < len(base):
        return base[index]
    extra = index - len(base)
    openers = OPENERS[language]
    opener = openers[extra % len(openers)]
    tail = TAILS[language][(extra // len(openers)) % len(TAILS[language])]
    body = base[extra % len(base)]
    return f"{opener} {tail} {body}"


def title_for(quote: str) -> str:
    words = quote.replace("—", " ").split()
    return " ".join(words[:4]).rstrip(".,;:।")


def build_pages(library: dict, out: Path) -> None:
    by_cat: dict[str, list[dict]] = {name: [] for name in SPECS}
    for item in library["items"]:
        by_cat[item["category"]].append(item)
    for items in by_cat.values():
        items.sort(key=lambda item: item["index"], reverse=True)

    pages_root = out / "v1" / "templates"
    if pages_root.exists():
        for stale in pages_root.rglob("*.json"):
            stale.unlink()

    for category, items in by_cat.items():
        for language in AUTHORED:
            payload = []
            for item in items:
                url = f"{HOST}/images/{category}/{item['index']}.jpg"
                payload.append(
                    {
                        "id": f"{category}_{language}_{item['index']}",
                        "url": url,
                        "thumbnailUrl": url,
                        "width": 720,
                        "height": 1280,
                        "kind": "photo",
                        "tags": category,
                        "title": title_for(item["quotes"][language]),
                        "quote": item["quotes"][language],
                        "language": language,
                        "license": "original",
                        "sourcePage": "",
                        "mirrored": True,
                        "addedOn": item["addedOn"],
                    }
                )
            total = len(payload)
            page_count = max(1, (total + PAGE - 1) // PAGE)
            for page in range(1, page_count + 1):
                body = {
                    "category": category,
                    "relationship": None,
                    "kind": "photo",
                    "terms": "",
                    "language": language,
                    "page": page,
                    "perPage": PAGE,
                    "total": total,
                    "items": payload[(page - 1) * PAGE : page * PAGE],
                    "stale": False,
                    "source": "original",
                    "license": "original",
                }
                path = pages_root / category / language / f"{page}.json"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps(body, ensure_ascii=False), encoding="utf-8")

    manifest = {
        "day": library["day"],
        "perCategory": max(len(items) for items in by_cat.values()),
        "pageSize": PAGE,
        "license": "original",
    }
    (out / "v1").mkdir(parents=True, exist_ok=True)
    (out / "v1" / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")


def ensure_images(library: dict, out: Path) -> int:
    made = 0
    for item in library["items"]:
        path = out / "images" / item["category"] / f"{item['index']}.jpg"
        if path.exists():
            continue
        render(item["category"], item["index"], path)
        made += 1
    return made


def extend(library: dict, count: int, day: str) -> int:
    added = 0
    seen = {
        (item["category"], language, item["quotes"][language])
        for item in library["items"]
        for language in AUTHORED
    }
    prefixes = {
        (item["category"], language, item["quotes"][language][:48])
        for item in library["items"]
        for language in AUTHORED
    }
    for category in SPECS:
        have = [item["index"] for item in library["items"] if item["category"] == category]
        nxt = (max(have) + 1) if have else 0
        for _ in range(count):
            quotes = {}
            for language in AUTHORED:
                q = quote_for(category, language, nxt)
                key = (category, language, q)
                prefix = (category, language, q[:48])
                if key in seen or prefix in prefixes:
                    raise SystemExit(f"refusing repeated quote for {category} {language} #{nxt}")
                seen.add(key)
                prefixes.add(prefix)
                quotes[language] = q
            library["items"].append(
                {"category": category, "index": nxt, "addedOn": day, "quotes": quotes}
            )
            nxt += 1
            added += 1
    library["day"] = day
    return added


def fresh_library(day: str) -> dict:
    library = {"day": day, "items": []}
    per = authored_count("GoodMorning")
    extend(library, per, day)
    return library


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--daily", type=int, default=0, help="append this many new designs per category when the IST day changed")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    state_path = args.out / "library.json"
    day = today()
    if state_path.exists():
        library = json.loads(state_path.read_text(encoding="utf-8"))
        if args.daily and library.get("day") != day:
            added = extend(library, args.daily, day)
            print(f"added {added} designs for {day}")
        elif args.daily:
            print(f"already published {day}")
    else:
        library = fresh_library(day)
        print(f"seeded {len(library['items'])} designs")
    # Every quote in a category and language must stay unique, including its opening.
    check: dict[tuple[str, str], set[str]] = {}
    for item in library["items"]:
        for language, quote in item["quotes"].items():
            bucket = check.setdefault((item["category"], language), set())
            if quote in bucket or quote[:48] in {q[:48] for q in bucket}:
                raise SystemExit(f"duplicate in {item['category']} {language}: {quote}")
            bucket.add(quote)
    made = ensure_images(library, args.out)
    build_pages(library, args.out)
    state_path.write_text(json.dumps(library, ensure_ascii=False), encoding="utf-8")
    (args.out / "LICENSE.txt").write_text(
        "Original MeraMann catalogue. Wording and pictures were created for MeraMann.\n",
        encoding="utf-8",
    )
    print(f"rendered {made} new images, day {library['day']}")


if __name__ == "__main__":
    sys.exit(main())

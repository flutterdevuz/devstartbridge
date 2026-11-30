import re
from typing import Optional


def is_vowel_latin(ch: str) -> bool:
    return ch.lower() in "aeiouoʻo'o’"


def is_vowel_cyrillic(ch: str) -> bool:
    return ch.lower() in "аеёиоуэюяў"


def latin_to_cyrillic(text: Optional[str]) -> str:
    """O'zbek tili lotin alifbosidagi matnni kirill alifbosiga o'giradi.
    Barcha qoidalar, qo'shma harflar (sh, ch, o', g', yo, yu, ya, ye) va
    so'z boshidagi 'e' -> 'э' qoidalarini to'liq inobatga oladi.
    """
    if not text:
        return "" if text is not None else ""

    # Normalizatsiya: turli apostroflarni yagona ' ga keltirish
    s = text.replace("ʻ", "'").replace("’", "'").replace("`", "'")

    # So'zlarni tokenlarga ajratib, e/ye va boshqa qoidalarni aniq qo'llash
    def convert_word(word: str) -> str:
        if not word:
            return ""

        res = []
        i = 0
        n = len(word)

        while i < n:
            ch = word[i]
            nxt = word[i + 1] if i + 1 < n else ""
            nxt2 = word[i + 2] if i + 2 < n else ""
            ch_low = ch.lower()
            pair_low = (ch + nxt).lower()

            # 1. Sh / CH / O' / G' / YO / YU / YA / YE tekshirish
            if pair_low == "sh":
                res.append("Ш" if ch.isupper() else "ш")
                i += 2
                continue
            if pair_low == "ch":
                res.append("Ч" if ch.isupper() else "ч")
                i += 2
                continue
            if pair_low in ("o'", "o‘", "o’"):
                res.append("Ў" if ch.isupper() else "ў")
                i += 2
                continue
            if pair_low in ("g'", "g‘", "g’"):
                res.append("Ғ" if ch.isupper() else "ғ")
                i += 2
                continue
            if pair_low == "yo":
                res.append("Ё" if ch.isupper() else "ё")
                i += 2
                continue
            if pair_low == "yu":
                res.append("Ю" if ch.isupper() else "ю")
                i += 2
                continue
            if pair_low == "ya":
                res.append("Я" if ch.isupper() else "я")
                i += 2
                continue
            if pair_low == "ye":
                res.append("Е" if ch.isupper() else "е")
                i += 2
                continue

            # 2. So'z boshidagi yoki unlidan keyingi 'e' -> 'э', undoshdan keyin 'e'
            if ch_low == "e":
                is_start = (i == 0)
                is_after_vowel = (i > 0 and is_vowel_latin(word[i - 1]))
                if is_start or is_after_vowel:
                    res.append("Э" if ch.isupper() else "э")
                else:
                    res.append("Е" if ch.isupper() else "е")
                i += 1
                continue

            # 3. Tuturuq belgisi ' -> ъ (masalan a'lo -> аъло, san'at -> санъат)
            if ch == "'":
                if i > 0 and i + 1 < n and word[i - 1].isalpha() and word[i + 1].isalpha():
                    res.append("ъ")
                else:
                    res.append("'")
                i += 1
                continue

            # 4. Oddiy harflar xaritasi
            mapping = {
                'a': 'а', 'b': 'б', 'd': 'д', 'f': 'ф', 'g': 'г',
                'h': 'ҳ', 'i': 'и', 'j': 'ж', 'k': 'к', 'l': 'л',
                'm': 'м', 'n': 'н', 'o': 'о', 'p': 'п', 'q': 'қ',
                'r': 'р', 's': 'с', 't': 'т', 'u': 'у', 'v': 'в',
                'x': 'х', 'y': 'й', 'z': 'з'
            }

            if ch_low in mapping:
                c_trans = mapping[ch_low]
                res.append(c_trans.upper() if ch.isupper() else c_trans)
                i += 1
            else:
                res.append(ch)
                i += 1

        return "".join(res)

    # Matnni so'zlar va boshqa belgilarga ajratib o'tkazish
    tokens = re.split(r'(\b[a-zA-Z\']+\b)', s)
    out = []
    for token in tokens:
        if re.match(r'^[a-zA-Z\']+$', token):
            out.append(convert_word(token))
        else:
            out.append(token)

    return "".join(out)


def cyrillic_to_latin(text: Optional[str]) -> str:
    """O'zbek tili kirill alifbosidagi matnni lotin alifbosiga o'giradi.
    Barcha qoidalar, 'е' (ye/e), 'э' (e), 'ё' (yo), 'ю' (yu), 'я' (ya),
    'ц' (ts), 'ў' (o'), 'ғ' (g'), 'ҳ' (h), 'қ' (q), 'ъ' (') larni to'liq inobatga oladi.
    """
    if not text:
        return "" if text is not None else ""

    def convert_cyrillic_word(word: str) -> str:
        if not word:
            return ""

        res = []
        i = 0
        n = len(word)

        while i < n:
            ch = word[i]
            nxt = word[i + 1] if i + 1 < n else ""
            ch_low = ch.lower()

            # 1. Harf 'е' / 'Е': So'z boshida yoki unlidan keyin 'ye', undoshdan keyin 'e'
            if ch_low == "е":
                is_start = (i == 0)
                is_after_vowel = (i > 0 and (is_vowel_cyrillic(word[i - 1]) or word[i - 1] in "ъьЪЬ"))
                is_upper = ch.isupper()
                is_next_upper = nxt.isupper() if nxt else False

                if is_start or is_after_vowel:
                    if is_upper:
                        res.append("YE" if is_next_upper else "Ye")
                    else:
                        res.append("ye")
                else:
                    res.append("E" if is_upper else "e")
                i += 1
                continue

            # 2. Murakkab kirill harflari: ё, ю, я, ц, ў, ғ, ш, ч
            complex_map = {
                'ё': ('yo', 'Yo', 'YO'),
                'ю': ('yu', 'Yu', 'YU'),
                'я': ('ya', 'Ya', 'YA'),
                'ц': ('ts', 'Ts', 'TS'),
                'ш': ('sh', 'Sh', 'SH'),
                'ч': ('ch', 'Ch', 'CH'),
                'ў': ("o'", "O'", "O'"),
                'ғ': ("g'", "G'", "G'"),
            }

            if ch_low in complex_map:
                low_val, cap_val, up_val = complex_map[ch_low]
                if ch.isupper():
                    res.append(up_val if (nxt and nxt.isupper()) else cap_val)
                else:
                    res.append(low_val)
                i += 1
                continue

            # 3. 'э' / 'Э' -> 'e' / 'E'
            if ch_low == "э":
                res.append("E" if ch.isupper() else "e")
                i += 1
                continue

            # 4. Tuturuq / qattiqlik belgisi 'ъ', 'ь' -> "'"
            if ch_low in ("ъ", "ь"):
                res.append("'")
                i += 1
                continue

            # 5. Oddiy kirill harflari
            simple_map = {
                'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd',
                'ж': 'j', 'з': 'z', 'и': 'i', 'й': 'y', 'к': 'k',
                'л': 'l', 'м': 'm', 'н': 'n', 'о': 'o', 'п': 'p',
                'р': 'r', 'с': 's', 'т': 't', 'у': 'u', 'ф': 'f',
                'х': 'x', 'ҳ': 'h', 'қ': 'q'
            }

            if ch_low in simple_map:
                c_trans = simple_map[ch_low]
                res.append(c_trans.upper() if ch.isupper() else c_trans)
                i += 1
            else:
                res.append(ch)
                i += 1

        return "".join(res)

    # Matnni so'zlar va belgilarga ajratib o'tkazish
    tokens = re.split(r'(\b[а-яА-ЯёЁўЎғҒқҚҳҲъЪьЬ]+\b)', text)
    out = []
    for token in tokens:
        if re.match(r'^[а-яА-ЯёЁўЎғҒқҚҳҲъЪьЬ]+$', token):
            out.append(convert_cyrillic_word(token))
        else:
            out.append(token)

    return "".join(out)


def transliterate(text: Optional[str], target_lang: str) -> str:
    """Matnni ko'rsatilgan uz yoki uz_cyrl tiliga transliteratsiya qiladi."""
    if not text:
        return ""
    if target_lang == "uz_cyrl":
        return latin_to_cyrillic(text)
    elif target_lang == "uz":
        return cyrillic_to_latin(text)
    return text

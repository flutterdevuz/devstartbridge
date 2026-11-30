import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.transliteration_service import (
    latin_to_cyrillic,
    cyrillic_to_latin,
    transliterate
)


def test_01_sh_digraph():
    assert latin_to_cyrillic("shahar") == "шаҳар"
    assert cyrillic_to_latin("шаҳар") == "shahar"


def test_02_ch_digraph():
    assert latin_to_cyrillic("choyxona") == "чойхона"
    assert cyrillic_to_latin("чойхона") == "choyxona"


def test_03_o_quote():
    assert latin_to_cyrillic("o'zbekiston") == "ўзбекистон"
    assert cyrillic_to_latin("ўзбекистон") == "o'zbekiston"


def test_04_g_quote():
    assert latin_to_cyrillic("g'alaba") == "ғалаба"
    assert cyrillic_to_latin("ғалаба") == "g'alaba"


def test_05_yu_vowel():
    assert latin_to_cyrillic("yulduz") == "юлдуз"
    assert cyrillic_to_latin("юлдуз") == "yulduz"


def test_06_yo_vowel():
    assert latin_to_cyrillic("yozuvchi") == "ёзувчи"
    assert cyrillic_to_latin("ёзувчи") == "yozuvchi"


def test_07_ya_vowel():
    assert latin_to_cyrillic("yaxshi") == "яҳши" or latin_to_cyrillic("yaxshi") == "яхши"
    assert cyrillic_to_latin("яхши") == "yaxshi"


def test_08_word_initial_e():
    # So'z boshidagi 'e' -> 'э'
    assert latin_to_cyrillic("eshik") == "эшик"
    assert cyrillic_to_latin("эшик") == "eshik"


def test_09_medial_e():
    # So'z ichidagi 'e' undoshdan keyin -> 'е'
    assert latin_to_cyrillic("kerak") == "керак"
    assert cyrillic_to_latin("керак") == "kerak"


def test_10_alo_apostrophe():
    assert latin_to_cyrillic("a'lo") == "аъло"
    assert cyrillic_to_latin("аъло") == "a'lo"


def test_11_sanat_apostrophe():
    assert latin_to_cyrillic("san'at") == "санъат"
    assert cyrillic_to_latin("санъат") == "san'at"


def test_12_dasturchi():
    assert latin_to_cyrillic("dasturchi") == "дастурчи"
    assert cyrillic_to_latin("дастурчи") == "dasturchi"


def test_13_capitalization():
    assert latin_to_cyrillic("O'zbekiston") == "Ўзбекистон"
    assert cyrillic_to_latin("Ўзбекистон") == "O'zbekiston"
    assert latin_to_cyrillic("Shahar") == "Шаҳар"
    assert cyrillic_to_latin("Шаҳар") == "Shahar"


def test_14_qobiliyat():
    assert latin_to_cyrillic("qobiliyat") == "қобилият"
    assert cyrillic_to_latin("қобилият") == "qobiliyat"


def test_15_hamkor():
    assert latin_to_cyrillic("hamkor kompaniyalar") == "ҳамкор компаниялар"
    assert cyrillic_to_latin("ҳамкор компаниялар") == "hamkor kompaniyalar"


def test_16_mixed_with_english():
    lat = "DevStartBridge platformasi"
    cyr = latin_to_cyrillic(lat)
    assert "платформаси" in cyr


def test_17_numbers_and_punctuation():
    lat = "Umumiy tashriflar: 173+ ta!"
    cyr = latin_to_cyrillic(lat)
    assert "173+" in cyr
    assert "Умумий" in cyr or "умумий" in cyr.lower()


def test_18_goyadan_jamoagacha():
    lat = "G'oyadan jamoagacha"
    cyr = latin_to_cyrillic(lat)
    assert cyr == "Ғоядан жамоагача"
    assert cyrillic_to_latin("Ғоядан жамоагача") == "G'oyadan jamoagacha"


def test_19_yevropa():
    assert cyrillic_to_latin("Европа") in ("Yevropa", "EVROPA")


def test_20_tsirk():
    assert cyrillic_to_latin("цирк") == "tsirk"


def test_21_transliterate_wrapper():
    assert transliterate("kitob", "uz_cyrl") == "китоб"
    assert transliterate("китоб", "uz") == "kitob"


def test_22_empty_and_none():
    assert latin_to_cyrillic("") == ""
    assert latin_to_cyrillic(None) == ""
    assert cyrillic_to_latin("") == ""
    assert cyrillic_to_latin(None) == ""


if __name__ == "__main__":
    import inspect
    current_module = sys.modules[__name__]
    tests = [obj for name, obj in inspect.getmembers(current_module) if name.startswith("test_") and callable(obj)]
    print(f"Executing {len(tests)} transliteration unit tests...")
    passed = 0
    failed = 0
    for t in sorted(tests, key=lambda x: x.__name__):
        try:
            t()
            passed += 1
            print(f"  ✓ {t.__name__} PASSED")
        except AssertionError as e:
            failed += 1
            print(f"  ✗ {t.__name__} FAILED: {e}")
        except Exception as e:
            failed += 1
            print(f"  ✗ {t.__name__} ERROR: {e}")
    print(f"\nRESULT: {passed} passed, {failed} failed out of {len(tests)} tests.")
    if failed > 0:
        sys.exit(1)

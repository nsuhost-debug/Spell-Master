"""Offline dictionary lookup and an FM Abhaya prototype codec."""

import re
import unicodedata
from difflib import get_close_matches

FM_BASE = {
    "w": "අ", "wd": "ආ", "b": "ඉ", "B": "ඊ", "W": "උ",
    "t": "එ", "ta": "ඒ", "T": "ඔ", "l": "ක", ".": "ග",
    "X": "ඞ", "p": "ච", "c": "ජ", "g": "ට", "v": "ඩ",
    "K": "ණ", ";": "ත", "O": "ධ", "k": "න", "m": "ප",
    "n": "බ", "u": "ම", "h": "ය", "r": "ර", ",": "ල",
    "j": "ව", "Y": "ශ", "I": "ෂ", "i": "ස", "y": "හ",
    "<": "ළ", "F": "ෆ", "o": "ද", "U": "ඹ", "N": "භ",
    "d": "ා", "e": "ැ", "E": "ෑ", "s": "ි", "S": "ී",
    "q": "ු", "Q": "ූ", "D": "ෘ", "f": "ෙ", "a": "්",
    "x": "ං", "H": "්‍ය", "%": "්‍ර", "ß": "රි",
    "Í": "රී", "¾": "ර්‍", "ÿ": "දු", "¥": "දූ", "ï": "ම්",
}

PRE_VOWELS = {"f": "ෙ", "ff": "ෛ"}
POST_VOWELS = {"d": "ො", "da": "ෝ", "a": "ේ"}
CONSONANT = r"[ක-ෆ](?:්‍[යර])?"
BASE_KEYS = "".join(key for key, value in FM_BASE.items()
                    if len(key) == len(value) == 1 and re.fullmatch(CONSONANT, value))
FM_CLUSTER = re.compile(
    r"(ff?)([" + re.escape(BASE_KEYS) + r"])([H%]?)(da|d|a)?"
)
FM_TOKEN = re.compile("|".join(
    re.escape(key) for key in sorted(FM_BASE, key=len, reverse=True)
))
REVERSE = {value: key for key, value in FM_BASE.items()}
REVERSE.update({"අ": "w", "එ": "t", "ත": ";", "ක": "l", "ග": ".", "ය": "h"})
UNICODE_CLUSTER = re.compile("(" + CONSONANT + r")([ෙේෛොෝ])")
FM_VOWEL = {"ෙ": ("f", ""), "ේ": ("f", "a"), "ෛ": ("ff", ""),
            "ො": ("f", "d"), "ෝ": ("f", "da")}
REVERSE_TOKEN = re.compile("|".join(
    re.escape(key) for key in sorted(REVERSE, key=len, reverse=True)
))


def fm_to_unicode(raw):
    def decode_cluster(match):
        prefix, consonant, join, suffix = match.groups()
        vowel = POST_VOWELS[suffix] if prefix == "f" and suffix else PRE_VOWELS[prefix]
        return FM_BASE[consonant] + FM_BASE.get(join, "") + vowel

    raw = FM_CLUSTER.sub(decode_cluster, raw)
    return FM_TOKEN.sub(lambda match: FM_BASE[match[0]], raw)


def unicode_to_fm(word):
    word = unicodedata.normalize("NFC", word)

    def encode_cluster(match):
        prefix, suffix = FM_VOWEL[match[2]]
        cluster = REVERSE_TOKEN.sub(lambda token: REVERSE[token[0]], match[1])
        return prefix + cluster + suffix

    word = UNICODE_CLUSTER.sub(encode_cluster, word)
    encoded = REVERSE_TOKEN.sub(lambda token: REVERSE[token[0]], word)
    if re.search(r"[\u0d80-\u0dff\u200d]", encoded):
        return None
    return encoded


def sinhala_suggestions(word, words):
    if word in words:
        return True, []
    candidates = get_close_matches(word, words, n=5, cutoff=0.64)
    return False, [(candidate, raw) for candidate in candidates
                   if (raw := unicode_to_fm(candidate)) is not None
                   and fm_to_unicode(raw) == candidate]

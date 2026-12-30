#!/usr/bin/env python3
"""
SDRME_SDR voice transcription engine (v0.2.59-alpha): local, offline Whisper speech-to-text.

Changelog (UTC):
- 2026-12-13T21:30:00Z: Created. faster-whisper (CTranslate2) in its own process, next to the RSP1A bridge but never
  inside it, so transcription can never take the GIL or a core from the bridge's DSP thread. Below-normal process
  priority, a small CPU thread count, one job at a time, a bounded queue. The web app finds speech with its own
  voice activity detector and posts each spoken segment here (16 kHz mono float32); this process answers with the
  text, the detected language and the timings.
- 2026-12-13T23:25:00Z: v0.2.60-alpha (branch auto-lna-fix): added offline multi-language translation (`translate_to`,
  e.g. Portuguese `pt` / Brazilian Portuguese `pb`, English `en`, Spanish `es`, French `fr`, German `de`, etc.).
  English keeps Whisper's single-pass `task="translate"` (and falls back to CTranslate2 on `large-v3-turbo`); other
  target languages reuse the already-installed `ctranslate2` engine with lightweight Argos OpenNMT `.argosmodel`
  packages (~40 MB each, downloaded once into `%LOCALAPPDATA%\\SDRME_SDR\\translate-models`), tokenized with
  `sentencepiece` (plus a pure-Python subword-nmt BPE fallback). Zero PyTorch / Stanza bloat.
- 2026-12-13T23:47:00Z: v0.2.60-alpha (branch auto-lna-fix): escaped Windows path backslashes in docstring to eliminate
  Python 3.12+ SyntaxWarning on startup.
- 2026-12-13T23:59:00Z: v0.2.60-alpha (branch auto-lna-fix): expose `cuda_fallback` in /status when CUDA fails and
  falls back to CPU (e.g. missing cublas64_12.dll / cudnn) so the UI can show the NVIDIA GPU pip install hint.
- 2026-12-14T05:55:00Z: v0.2.61-alpha (branch stt-ui-options): fix SentencePiece detokenization leaving U+2581 (`▁`)
  word-boundary symbols in translated output (e.g. Argos `en_pb` / `en_pt` whose CTranslate2 `shared_vocabulary.json`
  has 60k tokens beyond the bundled `sentencepiece.model`); join pieces and replace `▁` with space directly.
- 2026-12-30T18:50:00Z: text nobody said (next version, branch fix/startup-source-last-connected): invented subtitle
  credits are cut out before the translation (strip_credits), endless repeats are shortened (collapse_repeats), the
  translator is stopped when it loops and the original text is shown (TranslatorLoop), pieces without letters are not
  translated, polite words such as "thank you" are dropped only when the model is unsure of them.

Run by the local server (server.ts: POST /api/stt/start) as:
    python bridge/stt_server.py --host 127.0.0.1 --port 8766
Other commands (PowerShell, repo folder):
    python bridge/stt_server.py --check                   # are faster-whisper / sentencepiece / CUDA available? (JSON)
    python bridge/stt_server.py --download small          # fetch a Whisper model now, so the first transcript is not slow
    python bridge/stt_server.py --download-translate pt   # pre-fetch the offline English->Portuguese translator (~40 MB)
    python bridge/stt_server.py --file speech.wav         # transcribe a WAV file (test)

HTTP API (loopback only; the web app reaches it through server.ts /api/stt/*):
    GET  /status      engine state, model, device, queue length, last error
    POST /config      JSON {model, device, compute_type, threads, language, task, translate_to, ham_prompt, beam_size}
    POST /transcribe  body = little-endian float32 mono 16 kHz samples; header X-SDRME-Meta = JSON (echoed back)
                      answer: {ok, text, original_text, language, language_probability, translated_to,
                               translation_error, segments, audio_s, processing_s, meta}
                      429 when the queue is full (the app drops that segment and says so)

Requirements: pip install -r bridge/requirements-stt.txt (faster-whisper + sentencepiece).
Models are downloaded on first use into %LOCALAPPDATA%\\SDRME_SDR\\whisper-models and translate-models
(Windows) or ~/.cache/sdrme_sdr/{whisper-models,translate-models}, or SDRME_STT_MODEL_DIR / SDRME_TRANSLATE_MODEL_DIR.
A folder path can be given as the model name to use a model that is already on disk (no download).
"""
from __future__ import annotations

import argparse
import json
import os
import queue
import re
import shutil
import sys
import tempfile
import threading
import time
import traceback
import urllib.request
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# Same rule as the bridge: numpy / CTranslate2 must not fan out to every core.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

# [2026-12-13T23:25:00Z] Original: VERSION = "0.2.59-alpha"
# [2026-12-14T05:55:00Z] Original: VERSION = "0.2.60-alpha"
VERSION = "0.2.61-alpha"
SAMPLE_RATE = 16000
MAX_QUEUE = 6
MAX_SEGMENT_S = 60.0

# Multilingual Whisper models faster-whisper can download by name. The .en models cannot detect the language, so
# they are not offered; large-v3-turbo was not trained for Whisper's built-in translate task (uses LocalTranslator instead).
KNOWN_MODELS = ["tiny", "base", "small", "medium", "large-v3-turbo", "large-v3"]
NO_TRANSLATE_MODELS = {"large-v3-turbo", "turbo"}
ARGOS_INDEX_URL = "https://raw.githubusercontent.com/argosopentech/argospm-index/main/index.json"
ARGOS_INDEX_TTL_S = 7 * 24 * 3600

# A prompt in the style of an amateur-radio contact. Whisper continues the prompt's style, which fixes "Tiki contest"
# into "CQ contest" and phonetics into the NATO spellings (tested on a user's 28.324 MHz USB recording).
HAM_PROMPT = (
    "Amateur radio. CQ contest, CQ CQ, this is. Alfa Bravo Charlie Delta Echo Foxtrot Golf Hotel India Juliett Kilo "
    "Lima Mike November Oscar Papa Quebec Romeo Sierra Tango Uniform Victor Whiskey X-ray Yankee Zulu. "
    "QSL, QRZ, 59, roger, over."
)

# Whisper's well-known inventions on noise / music. A segment whose whole text is one of these is dropped.
# Compared without upper case and without punctuation at the ends (_plain). Subtitle credits are in CREDIT_PATTERNS.
HALLUCINATIONS = {
    "thanks for watching", "thank you for watching", "please subscribe", "subscribe to the channel",
    "música", "music", "продолжение следует", "спасибо за просмотр", "ご視聴ありがとうございました", "시청해주셔서 감사합니다",
}

# Also typical inventions on noise, but people say them on the air too: dropped only when the model is unsure.
MAYBE_HALLUCINATIONS = {
    "thank you", "thank you very much", "you", "bye", "gracias", "muchas gracias", "merci", "obrigado", "obrigada",
    "danke", "vielen dank", "grazie", "спасибо", "ευχαριστώ", "σας ευχαριστώ", "ευχαριστώ πολύ",
}

# Whisper learned from subtitled videos and writes the subtitlers' credits when it hears noise or a pause, alone or
# joined to real speech. Each pattern covers the credit only, so the speech around it stays.
_CAPTION_WORDS = (
    r"(?:subtitles?|captions?|closed captions?|subtítulos?|subtitulado|legendas?|legendagem|sous-titres?|sous-titrage|"
    r"untertitel|untertitelung|sottotitoli|ondertiteling|ondertitels?|ondertiteld|napisy|titulky|undertexter|undertekster|"
    r"teksting|tekstet|tekstitys|feliratok?|altyazı|subtitrarea?|υπότιτλοι|υποτιτλισμός|субтитры|субтитри|титры)"
)
CREDIT_PATTERNS = [re.compile(p, re.IGNORECASE) for p in (
    # "Υπότιτλοι AUTHORWAVE", with small spelling changes
    r"(?:υπότιτλοι|υποτιτλισμός|subtitles?)?\W{0,3}\bauthor\s?-?wave\b",
    # "Субтитры создавал DimaTorzok", "Субтитры сделал ...", "Субтитри створив ..."
    _CAPTION_WORDS + r"\s+(?:\w+\s+){0,3}(?:dima\s?torzok|дима\s?торзок)\b",
    r"\bdima\s?torzok\b",
    r"субтитры\s+(?:делал|сделал|создал|создавал|подготовил|подогнал)\w*\s+[«\"]?\w+[»\"]?",
    # "Редактор субтитров А.Семкин Корректор А.Егорова"
    r"редактор\s+субтитров\s+(?:\w\.\s*){1,2}\w+",
    r"корректор\s+(?:\w\.\s*){1,2}\w+",
    # "Subtitles by the Amara.org community" and the same in other languages
    _CAPTION_WORDS + r"[^.!?\n]{0,60}?\bamara\s?\.\s?org\b(?:[\s-]+(?:community|gemeinschaft|gemenskapen|gemeenschap|közösség))?",
    # Broadcasters and subtitle companies
    r"untertitel(?:ung)?\s+(?:im\s+auftrag\s+)?des\s+(?:zdf|ard|wdr|ndr|swr|br|mdr)(?:\s+für\s+funk)?(?:,?\s*(?:19|20)\d\d)?",
    r"sous-titrage\s+(?:st\s?['’]\s?501|société\s+radio-canada|fr\s?\?)",
    r"sottotitoli\s+(?:e\s+revisione\s+)?a\s+cura\s+di\s+qtss",
    r"altyazı\s+m\.\s?k\b",
    r"titulky\s+vytvořil\s+johnyx",
    r"(?:tekstet|teksting)\s+av\s+nicolai\s+winther",
    r"(?:transcription|subtitles|captions)\s+by\s+castingwords",
    r"transcrição\s+e\s+legendas\s+pedro\s+negri",
    r"한글\s?자막\s+by\s+\w+",
    r"字幕\s*由\s*amara\.org\s*社[区區]提供",
    r"中文字幕志[愿願]者\s*\w{2,4}",
)]
# A whole segment such as "Subtitles by somebody" or "Legendas: Nome Sobrenome": caption word, connector, a few words.
CREDIT_LINE = re.compile(
    r"^\W*" + _CAPTION_WORDS + r"\s*(?::|\b(?:by|por|pela|pelo|par|von|di|door|av|af|przez|από)\b)\s*[^\s.!?]+(?:[\s.]+[^\s.!?]+){0,4}[\s.!?]*$",
    re.IGNORECASE,
)


def _plain(text: str) -> str:
    return re.sub(r"^[\W_]+|[\W_]+$", "", text.strip().lower())


def strip_credits(text: str) -> str:
    """Removes invented subtitle credits; the rest of the text is kept."""
    out = " ".join(s for s in _split_sentences(text) if not CREDIT_LINE.match(s))
    for pat in CREDIT_PATTERNS:
        out = pat.sub(" ", out)
    if out == " ".join(_split_sentences(text)):
        return text.strip()
    out = re.sub(r"\s+", " ", out).strip()
    out = re.sub(r"^[\s.,;:!?…-]+", "", out)      # punctuation that belonged to the credit
    return out if _plain(out) else ""


def is_prompt_echo(text: str) -> bool:
    """On noise Whisper can repeat HAM_PROMPT ("QSL, QRZ, 59, roger, over."): 5 or more of its words, in its order."""
    words = re.findall(r"[\w-]+", text.lower())
    prompt = iter(re.findall(r"[\w-]+", HAM_PROMPT.lower()))
    return len(words) >= 5 and all(w in prompt for w in words)


MAX_REPEATS = 5     # more repeats in a row than this are a loop of the model, not speech ("CQ CQ CQ CQ" stays)
KEEP_REPEATS = 3


def collapse_repeats(text: str) -> str:
    """Shortens endless repeats: "aaaaaaaa", "hahahahahaha", "the same words the same words ...". Digits are kept."""
    # One character or a short group inside a word
    out = re.sub(r"([^\W\d_])\1{%d,}" % MAX_REPEATS, r"\1\1\1", text)
    out = re.sub(r"([^\w\s])\1{%d,}" % MAX_REPEATS, r"\1\1\1", out)
    out = re.sub(r"((?:[^\W\d_]|-){2,12}?)\1{%d,}" % MAX_REPEATS, r"\1\1\1", out)
    # A word or a phrase of up to 12 words
    words = out.split()
    keys = [_plain(w) or w for w in words]
    res: list[str] = []
    i = 0
    while i < len(words):
        for n in range(1, 13):
            unit = keys[i:i + n]
            if len(unit) < n or all(k.isdigit() for k in unit):
                continue
            reps = 1
            while keys[i + reps * n:i + (reps + 1) * n] == unit:
                reps += 1
            if reps > MAX_REPEATS:
                res.extend(words[i:i + KEEP_REPEATS * n])
                i += reps * n
                break
        else:
            res.append(words[i])
            i += 1
    return " ".join(res)


class TranslatorLoop(RuntimeError):
    """The translation model repeats itself instead of ending the sentence."""

    def __init__(self):
        super().__init__("the translator got stuck on this line, so the original text is shown")


def default_model_dir() -> str:
    env = os.environ.get("SDRME_STT_MODEL_DIR")
    if env:
        return env
    if sys.platform == "win32" and os.environ.get("LOCALAPPDATA"):
        return os.path.join(os.environ["LOCALAPPDATA"], "SDRME_SDR", "whisper-models")
    return os.path.join(os.path.expanduser("~"), ".cache", "sdrme_sdr", "whisper-models")


def default_translate_dir() -> str:
    env = os.environ.get("SDRME_TRANSLATE_MODEL_DIR")
    if env:
        return env
    if sys.platform == "win32" and os.environ.get("LOCALAPPDATA"):
        return os.path.join(os.environ["LOCALAPPDATA"], "SDRME_SDR", "translate-models")
    return os.path.join(os.path.expanduser("~"), ".cache", "sdrme_sdr", "translate-models")


def _norm_target(code: object) -> str:
    if not isinstance(code, str):
        return ""
    c = code.strip().lower()
    if c in ("", "off", "none", "auto"):
        return ""
    return c


def _lang_base(code: str) -> str:
    """Normalize regional/script codes for same-language checks (e.g. pb -> pt, zt -> zh)."""
    c = (code or "").strip().lower().replace("_", "-").split("-")[0]
    if c == "pb":
        return "pt"
    if c == "zt":
        return "zh"
    return c


def _same_lang(a: str, b: str) -> bool:
    ba, bb = _lang_base(a), _lang_base(b)
    return bool(ba and bb and ba == bb)


def _split_sentences(text: str) -> list[str]:
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", text.strip()) if p.strip()]
    return parts or ([text.strip()] if text.strip() else [])


class _SubwordNmtBpe:
    """Pure-Python fallback for Argos packages that ship a text subword-nmt bpe.model (@@ separator)."""

    def __init__(self, path: str):
        self.ranks: dict[tuple[str, str], int] = {}
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                parts = line.split()
                if len(parts) >= 2:
                    pair = (parts[0], parts[1])
                    if pair not in self.ranks:
                        self.ranks[pair] = len(self.ranks)

    def _encode_word(self, word: str) -> list[str]:
        if len(word) <= 1:
            return [word]
        symbols = list(word[:-1]) + [word[-1] + "</w>"]
        while len(symbols) > 1:
            best_pair = None
            best_rank = None
            for i in range(len(symbols) - 1):
                pair = (symbols[i], symbols[i + 1])
                r = self.ranks.get(pair)
                if r is not None and (best_rank is None or r < best_rank):
                    best_rank = r
                    best_pair = pair
            if best_pair is None:
                break
            merged: list[str] = []
            i = 0
            while i < len(symbols):
                if i + 1 < len(symbols) and (symbols[i], symbols[i + 1]) == best_pair:
                    merged.append(symbols[i] + symbols[i + 1])
                    i += 2
                else:
                    merged.append(symbols[i])
                    i += 1
            symbols = merged
        if symbols[-1].endswith("</w>"):
            symbols[-1] = symbols[-1][:-4]
            if not symbols[-1]:
                symbols.pop()
        return [s + "@@" if idx < len(symbols) - 1 else s for idx, s in enumerate(symbols)]

    def encode(self, text: str) -> list[str]:
        words = re.findall(r"\w+|[^\w\s]", text, flags=re.UNICODE)
        out: list[str] = []
        for w in words:
            out.extend(self._encode_word(w))
        return out

    def decode(self, tokens: list[str]) -> str:
        joined = " ".join(tokens).replace("@@ ", "").replace("\u2581", " ")
        joined = re.sub(r"\s+", " ", joined)
        return re.sub(r"\s+([.,!?;:])", r"\1", joined).strip()


# [2026-12-14T05:55:00Z] Argos v1.9 models (e.g. en_pb / en_pt) have a 60k CTranslate2 target vocab larger than
# sentencepiece.model; sp.decode() leaves U+2581 ("▁") intact on pieces absent from sentencepiece.model.
def _decode_sp_tokens(tokens: list[str]) -> str:
    cleaned = [
        t
        for t in tokens
        if t not in ("<s>", "</s>", "<unk>", "<pad>") and not (t.startswith(">>") and t.endswith("<<"))
    ]
    text = "".join(cleaned).replace("\u2581", " ")
    return re.sub(r"\s+", " ", text).strip()


class _ArgosPairTranslator:
    """Runs one extracted Argos .argosmodel package directly on CTranslate2 (no PyTorch / Stanza needed)."""

    def __init__(self, pkg_dir: str, threads: int):
        self.pkg_dir = pkg_dir
        model_dir = self._find_model_dir(pkg_dir)
        if not model_dir:
            raise RuntimeError(f"Translation model missing model/model.bin in {pkg_dir}")
        self._sp = None
        self._bpe = None
        tok_path = self._find_file(pkg_dir, "sentencepiece.model") or self._find_file(pkg_dir, "bpe.model")
        if not tok_path:
            raise RuntimeError(f"Translation model missing sentencepiece.model / bpe.model in {pkg_dir}")
        self._load_tokenizer(tok_path)

        import ctranslate2

        try:
            self.translator = ctranslate2.Translator(
                model_dir, device="cpu", compute_type="int8", inter_threads=1, intra_threads=max(1, threads)
            )
        except Exception:
            self.translator = ctranslate2.Translator(
                model_dir, device="cpu", compute_type="default", inter_threads=1, intra_threads=max(1, threads)
            )

    @staticmethod
    def _find_model_dir(root: str) -> str | None:
        for dirpath, _dirnames, filenames in os.walk(root):
            if "model.bin" in filenames:
                return dirpath
        return None

    @staticmethod
    def _find_file(root: str, filename: str) -> str | None:
        for dirpath, _dirnames, filenames in os.walk(root):
            if filename in filenames:
                return os.path.join(dirpath, filename)
        return None

    def _load_tokenizer(self, tok_path: str) -> None:
        is_text_bpe = False
        if os.path.basename(tok_path) == "bpe.model":
            try:
                with open(tok_path, "rb") as f:
                    head = f.read(64)
                if head.startswith(b"#version:") or b"\x00" not in head:
                    is_text_bpe = True
            except OSError:
                pass
        if is_text_bpe:
            self._bpe = _SubwordNmtBpe(tok_path)
            return
        try:
            import sentencepiece as spm
        except ImportError as exc:
            raise RuntimeError(
                "sentencepiece is required for offline translation to other languages. "
                "Install it once with: pip install -r bridge/requirements-stt.txt"
            ) from exc
        sp = spm.SentencePieceProcessor()
        sp.load(tok_path)
        self._sp = sp

    def _encode(self, sentence: str) -> list[str]:
        if self._sp is not None:
            return self._sp.encode(sentence, out_type=str)
        assert self._bpe is not None
        return self._bpe.encode(sentence)

    def _decode(self, tokens: list[str]) -> str:
        # [2026-12-14T05:55:00Z] Original: self._sp.decode(tokens).strip()
        return _decode_sp_tokens(tokens) if self._sp is not None else self._bpe.decode(tokens).strip()

    def _translate_sentence(self, sentence: str) -> str:
        tokens = self._encode(sentence)
        # A translation is about as long as its source. One that reaches this limit did not end by itself.
        limit = 3 * len(tokens) + 24
        # The second try forbids repeats. It is not used first, because it can change good translations.
        for guards in ({}, {"no_repeat_ngram_size": 3, "repetition_penalty": 1.2}):
            results = self.translator.translate_batch([tokens], beam_size=4, max_decoding_length=limit, **guards)
            if not results or not results[0].hypotheses:
                return ""
            hyp = results[0].hypotheses[0]
            out = self._decode(hyp)
            source_repeats = collapse_repeats(sentence) != " ".join(sentence.split())
            if len(hyp) < limit and (source_repeats or collapse_repeats(out) == " ".join(out.split())):
                return out
        raise TranslatorLoop()

    def translate(self, text: str) -> str:
        # A piece without any letter or digit ("...", "-") makes the model invent a sentence: leave it as it is.
        parts = [self._translate_sentence(s) if _plain(s) else s for s in _split_sentences(text)]
        return " ".join(p for p in parts if p).strip()


class LocalTranslator:
    """Offline CTranslate2 translator backed by lightweight Argos OpenNMT .argosmodel packages (~40 MB per pair)."""

    def __init__(self, base_dir: str | None = None):
        self.base_dir = base_dir or default_translate_dir()
        self._lock = threading.Lock()
        self._loaded: dict[tuple[str, str, int], _ArgosPairTranslator] = {}
        self._index_cache: list[dict] | None = None

    def pair_dir(self, from_code: str, to_code: str) -> str:
        safe_from = re.sub(r"[^a-z0-9_-]", "", from_code.lower())
        safe_to = re.sub(r"[^a-z0-9_-]", "", to_code.lower())
        return os.path.join(self.base_dir, f"{safe_from}_{safe_to}")

    def is_installed(self, from_code: str, to_code: str) -> bool:
        d = self.pair_dir(from_code, to_code)
        return os.path.isdir(d) and _ArgosPairTranslator._find_model_dir(d) is not None

    def installed_pairs(self) -> list[str]:
        if not os.path.isdir(self.base_dir):
            return []
        out = []
        for name in sorted(os.listdir(self.base_dir)):
            if "_" not in name:
                continue
            full = os.path.join(self.base_dir, name)
            if os.path.isdir(full) and _ArgosPairTranslator._find_model_dir(full):
                a, b = name.split("_", 1)
                out.append(f"{a}->{b}")
        return out

    def _load_index(self, allow_network: bool = True) -> list[dict]:
        if self._index_cache is not None:
            return self._index_cache
        os.makedirs(self.base_dir, exist_ok=True)
        idx_path = os.path.join(self.base_dir, "index.json")
        cached: list[dict] | None = None
        fresh = False
        if os.path.isfile(idx_path):
            try:
                with open(idx_path, "r", encoding="utf-8") as f:
                    cached = json.load(f)
                fresh = (time.time() - os.path.getmtime(idx_path)) < ARGOS_INDEX_TTL_S
            except Exception:
                cached = None
        if cached and (fresh or not allow_network):
            self._index_cache = cached
            return cached
        if allow_network:
            try:
                req = urllib.request.Request(ARGOS_INDEX_URL, headers={"User-Agent": f"SDRME-SDR/{VERSION}"})
                with urllib.request.urlopen(req, timeout=20) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                if isinstance(data, list):
                    tmp = idx_path + ".tmp"
                    with open(tmp, "w", encoding="utf-8") as f:
                        json.dump(data, f)
                    os.replace(tmp, idx_path)
                    self._index_cache = data
                    return data
            except Exception as exc:
                if cached:
                    self._index_cache = cached
                    return cached
                raise RuntimeError(f"Could not fetch offline translation model index: {exc}") from exc
        return cached or []

    @staticmethod
    def _ver_key(v: object) -> tuple[int, ...]:
        nums = re.findall(r"\d+", str(v or "0"))
        return tuple(int(x) for x in nums) or (0,)

    def _find_entry(self, from_code: str, to_code: str, allow_network: bool = True) -> dict | None:
        fc, tc = from_code.strip().lower(), to_code.strip().lower()
        entries = [
            e for e in self._load_index(allow_network=allow_network)
            if isinstance(e, dict)
            and str(e.get("from_code", "")).lower() == fc
            and str(e.get("to_code", "")).lower() == tc
            and isinstance(e.get("links"), list)
            and e["links"]
        ]
        if not entries:
            return None
        entries.sort(key=lambda e: self._ver_key(e.get("package_version")), reverse=True)
        return entries[0]

    def has_direct_pair(self, from_code: str, to_code: str) -> bool:
        if self.is_installed(from_code, to_code):
            return True
        try:
            return self._find_entry(from_code, to_code, allow_network=True) is not None
        except Exception:
            return False

    def download_pair(self, from_code: str, to_code: str) -> str:
        target_dir = self.pair_dir(from_code, to_code)
        if self.is_installed(from_code, to_code):
            return target_dir
        entry = self._find_entry(from_code, to_code, allow_network=True)
        if not entry:
            raise RuntimeError(f"No offline translation model available for {from_code} -> {to_code}")
        os.makedirs(self.base_dir, exist_ok=True)
        last_exc: Exception | None = None
        for url in entry["links"]:
            if not isinstance(url, str) or not url.startswith(("https://", "http://")):
                continue
            tmp_zip = None
            tmp_dir = None
            try:
                print(f"[STT] downloading offline translator {from_code}->{to_code} from {url}", file=sys.stderr, flush=True)
                req = urllib.request.Request(url, headers={"User-Agent": f"SDRME-SDR/{VERSION}"})
                fd, tmp_zip = tempfile.mkstemp(prefix="sdrme_argos_", suffix=".zip", dir=self.base_dir)
                os.close(fd)
                with urllib.request.urlopen(req, timeout=120) as resp, open(tmp_zip, "wb") as out_f:
                    shutil.copyfileobj(resp, out_f, length=1024 * 128)
                tmp_dir = tempfile.mkdtemp(prefix="sdrme_argos_extract_", dir=self.base_dir)
                real_tmp = os.path.realpath(tmp_dir)
                with zipfile.ZipFile(tmp_zip, "r") as zf:
                    for member in zf.infolist():
                        dest = os.path.realpath(os.path.join(tmp_dir, member.filename))
                        if not (dest == real_tmp or dest.startswith(real_tmp + os.sep)):
                            raise RuntimeError(f"Unsafe path in translation archive: {member.filename}")
                        if member.is_dir():
                            os.makedirs(dest, exist_ok=True)
                        else:
                            os.makedirs(os.path.dirname(dest), exist_ok=True)
                            with zf.open(member, "r") as src_f, open(dest, "wb") as dst_f:
                                shutil.copyfileobj(src_f, dst_f)
                if os.path.exists(target_dir):
                    shutil.rmtree(target_dir, ignore_errors=True)
                os.replace(tmp_dir, target_dir)
                tmp_dir = None
                print(f"[STT] offline translator {from_code}->{to_code} ready in {target_dir}", file=sys.stderr, flush=True)
                return target_dir
            except Exception as exc:
                last_exc = exc
                print(f"[STT] download {url} failed: {exc}", file=sys.stderr, flush=True)
            finally:
                if tmp_zip and os.path.exists(tmp_zip):
                    try:
                        os.remove(tmp_zip)
                    except OSError:
                        pass
                if tmp_dir and os.path.exists(tmp_dir):
                    shutil.rmtree(tmp_dir, ignore_errors=True)
        raise RuntimeError(f"Could not download offline translator {from_code}->{to_code}: {last_exc}")

    def _get_pair(self, from_code: str, to_code: str, threads: int, on_loading=None) -> _ArgosPairTranslator:
        fc, tc = from_code.strip().lower(), to_code.strip().lower()
        key = (fc, tc, max(1, threads))
        with self._lock:
            if key in self._loaded:
                return self._loaded[key]
        if on_loading:
            on_loading()
        pkg_dir = self.download_pair(fc, tc)
        pair = _ArgosPairTranslator(pkg_dir, threads)
        with self._lock:
            self._loaded[key] = pair
        return pair

    def translate(self, text: str, from_code: str, to_code: str, threads: int = 2, on_loading=None) -> str:
        fc, tc = from_code.strip().lower(), to_code.strip().lower()
        if not text.strip() or _same_lang(fc, tc):
            return text.strip()
        if self.has_direct_pair(fc, tc):
            return self._get_pair(fc, tc, threads, on_loading=on_loading).translate(text)
        # Pivot via English when no direct non-English pair exists
        if not _same_lang(fc, "en") and not _same_lang(tc, "en"):
            mid = self._get_pair(fc, "en", threads, on_loading=on_loading).translate(text)
            return self._get_pair("en", tc, threads, on_loading=on_loading).translate(mid)
        raise RuntimeError(f"No offline translation model available for {fc} -> {tc}")


def lower_process_priority() -> None:
    """Below normal priority: the bridge, the browser's audio thread and fax / digital-mode programs always win."""
    try:
        if sys.platform == "win32":
            import ctypes

            BELOW_NORMAL_PRIORITY_CLASS = 0x00004000
            ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), BELOW_NORMAL_PRIORITY_CLASS)
        else:
            os.nice(10)
    except Exception:
        pass


def add_cuda_dll_dirs() -> None:
    """Windows: pip's nvidia-cublas-cu12 / nvidia-cudnn-cu12 wheels put their DLLs under site-packages/nvidia/*/bin."""
    if sys.platform != "win32" or not hasattr(os, "add_dll_directory"):
        return
    for base in sys.path:
        nv = os.path.join(base, "nvidia")
        if not os.path.isdir(nv):
            continue
        for sub in os.listdir(nv):
            b = os.path.join(nv, sub, "bin")
            if os.path.isdir(b):
                try:
                    os.add_dll_directory(b)
                    os.environ["PATH"] = b + os.pathsep + os.environ.get("PATH", "")
                except OSError:
                    pass


def check_environment() -> dict:
    info = {
        "version": VERSION, "python": sys.version.split()[0], "faster_whisper": None, "ctranslate2": None,
        "sentencepiece": None, "cuda_devices": 0, "cpu_count": os.cpu_count() or 1,
        "model_dir": default_model_dir(), "translate_model_dir": default_translate_dir(),
        "installed_translators": LocalTranslator().installed_pairs(), "error": None,
    }
    try:
        add_cuda_dll_dirs()
        import ctranslate2  # noqa: F401
        import faster_whisper

        info["faster_whisper"] = getattr(faster_whisper, "__version__", "?")
        info["ctranslate2"] = getattr(ctranslate2, "__version__", "?")
        try:
            info["cuda_devices"] = int(ctranslate2.get_cuda_device_count())
        except Exception:
            info["cuda_devices"] = 0
    except Exception as exc:  # faster-whisper not installed
        info["error"] = f"{type(exc).__name__}: {exc}"
    try:
        import sentencepiece

        info["sentencepiece"] = getattr(sentencepiece, "__version__", "?")
    except Exception:
        info["sentencepiece"] = None
    return info


def is_hallucination(text: str, no_speech_prob: float = 0.0, avg_logprob: float = 0.0) -> bool:
    t = _plain(text)
    if not t or t in HALLUCINATIONS:
        return True
    return t in MAYBE_HALLUCINATIONS and (no_speech_prob > 0.3 or avg_logprob < -0.6)


class Engine:
    """One faster-whisper model, one worker thread, jobs in order."""

    def __init__(self, threads: int):
        self.lock = threading.Lock()
        self.cfg = {
            "model": "small",
            "device": "auto",          # auto | cpu | cuda
            "compute_type": "auto",    # auto | int8 | int8_float16 | float16 | float32
            "threads": max(1, threads),
            "language": "auto",        # auto or an ISO code (en, es, pt, ...)
            "task": "transcribe",      # legacy: transcribe | translate (to English)
            # [2026-12-13T23:25:00Z] Target language code for offline translation ("" = off, "en", "pt", "pb", "es", ...)
            "translate_to": "",
            "ham_prompt": True,
            "beam_size": 5,
        }
        self.model = None
        self.loaded_key = None
        self.device_used = None
        self.compute_used = None
        self.state = "idle"           # idle | loading | loading_translator | ready | busy | error
        self.error = ""
        # [2026-12-13T23:59:00Z] Non-fatal reason when CUDA was attempted and fell back to CPU (e.g. missing cublas64_12.dll)
        self.cuda_fallback = ""
        self.translator = LocalTranslator()
        self.jobs: "queue.Queue[dict]" = queue.Queue()
        self.done = 0
        self.dropped = 0
        self.busy_s = 0.0
        self.audio_s = 0.0
        self.worker = threading.Thread(target=self._loop, name="stt-worker", daemon=True)
        self.worker.start()

    # ----- configuration -----
    def configure(self, patch: dict) -> dict:
        with self.lock:
            for k in ("model", "device", "compute_type", "language"):
                if isinstance(patch.get(k), str) and patch[k].strip():
                    self.cfg[k] = patch[k].strip()
            # [2026-12-13T23:25:00Z] Support translate_to (multi-language) while remaining compatible with legacy task
            if "translate_to" in patch:
                t = _norm_target(patch.get("translate_to"))
                self.cfg["translate_to"] = t
                self.cfg["task"] = "translate" if t == "en" else "transcribe"
            elif isinstance(patch.get("task"), str) and patch["task"].strip():
                task = patch["task"].strip()
                self.cfg["task"] = task
                if task == "translate":
                    if not self.cfg.get("translate_to"):
                        self.cfg["translate_to"] = "en"
                elif task == "transcribe":
                    self.cfg["translate_to"] = ""
            if "threads" in patch:
                try:
                    self.cfg["threads"] = max(1, min(16, int(patch["threads"])))
                except (TypeError, ValueError):
                    pass
            if "beam_size" in patch:
                try:
                    self.cfg["beam_size"] = max(1, min(8, int(patch["beam_size"])))
                except (TypeError, ValueError):
                    pass
            if "ham_prompt" in patch:
                self.cfg["ham_prompt"] = bool(patch["ham_prompt"])
            return dict(self.cfg)

    def status(self) -> dict:
        with self.lock:
            cfg = dict(self.cfg)
        return {
            "ok": True, "version": VERSION, "state": self.state, "error": self.error, "config": cfg,
            "model_loaded": self.loaded_key[0] if self.loaded_key else None,
            "device": self.device_used, "compute_type": self.compute_used,
            "queue": self.jobs.qsize(), "done": self.done, "dropped": self.dropped,
            # real-time factor: seconds of work per second of speech (< 1 keeps up)
            "rtf": round(self.busy_s / self.audio_s, 3) if self.audio_s > 0 else None,
            "models": KNOWN_MODELS, "model_dir": default_model_dir(),
            "installed_translators": self.translator.installed_pairs(),
            "cuda_fallback": self.cuda_fallback,
        }

    # ----- model -----
    def _ensure_model(self, cfg: dict) -> None:
        key = (cfg["model"], cfg["device"], cfg["compute_type"], cfg["threads"])
        if self.model is not None and self.loaded_key == key:
            return
        self.state = "loading"
        self.error = ""
        self.cuda_fallback = ""
        self.model = None
        add_cuda_dll_dirs()
        from faster_whisper import WhisperModel
        import ctranslate2

        want = cfg["device"]
        if want == "auto":
            try:
                want = "cuda" if ctranslate2.get_cuda_device_count() > 0 else "cpu"
            except Exception:
                want = "cpu"
        attempts = []
        if want == "cuda":
            attempts.append(("cuda", "float16" if cfg["compute_type"] == "auto" else cfg["compute_type"]))
        attempts.append(("cpu", "int8" if cfg["compute_type"] in ("auto", "float16", "int8_float16") else cfg["compute_type"]))
        last_exc = None
        cuda_err = ""
        for device, compute in attempts:
            try:
                m = WhisperModel(cfg["model"], device=device, compute_type=compute, cpu_threads=cfg["threads"],
                                 num_workers=1, download_root=default_model_dir())
                if device == "cuda":
                    # cuBLAS / cuDNN load lazily: run a tiny job now so a missing DLL falls back to the CPU here
                    import numpy as np
                    list(m.transcribe(np.zeros(SAMPLE_RATE, dtype=np.float32), language="en", beam_size=1)[0])
                self.model, self.loaded_key, self.device_used, self.compute_used = m, key, device, compute
                self.cuda_fallback = cuda_err if device != "cuda" else ""
                self.state = "ready"
                print(f"[STT] model {cfg['model']} on {device} ({compute}), {cfg['threads']} CPU threads", file=sys.stderr, flush=True)
                return
            except Exception as exc:
                last_exc = exc
                if device == "cuda":
                    cuda_err = str(exc)
                print(f"[STT] {cfg['model']} on {device} failed: {exc}", file=sys.stderr, flush=True)
        raise RuntimeError(f"Could not load Whisper model '{cfg['model']}': {last_exc}")

    # ----- jobs -----
    def submit(self, audio, meta: dict) -> dict:
        if self.jobs.qsize() >= MAX_QUEUE:
            self.dropped += 1
            return {"ok": False, "status": 429, "error": "Transcription queue full (segment dropped)", "meta": meta}
        job = {"audio": audio, "meta": meta, "event": threading.Event(), "result": None}
        self.jobs.put(job)
        if not job["event"].wait(timeout=600):
            return {"ok": False, "status": 504, "error": "Transcription timed out", "meta": meta}
        return job["result"]

    def _loop(self) -> None:
        while True:
            job = self.jobs.get()
            try:
                job["result"] = self._run(job["audio"], job["meta"])
            except Exception as exc:
                self.state = "error"
                self.error = str(exc)
                traceback.print_exc(file=sys.stderr)
                job["result"] = {"ok": False, "status": 500, "error": str(exc), "meta": job["meta"]}
            finally:
                job["event"].set()

    def _run_whisper(self, audio, lang: str, task: str, prompt: str | None, cfg: dict):
        segments, info = self.model.transcribe(
            audio,
            language=None if lang in ("", "auto") else _lang_base(lang),
            task=task,
            beam_size=cfg["beam_size"],
            vad_filter=True,                       # Silero VAD: second gate after the app's detector
            vad_parameters={"min_silence_duration_ms": 400, "speech_pad_ms": 300},
            condition_on_previous_text=False,      # each over is new: no run-away repeats
            initial_prompt=prompt,
            no_speech_threshold=0.6,
            compression_ratio_threshold=2.4,
            log_prob_threshold=-1.0,
            temperature=[0.0, 0.2, 0.4],
        )
        out = []
        for s in segments:
            text = collapse_repeats(strip_credits(s.text))
            if is_hallucination(text, s.no_speech_prob, s.avg_logprob):
                continue
            if s.no_speech_prob > 0.6 and s.avg_logprob < -0.8:
                continue
            if s.no_speech_prob > 0.5 and prompt and is_prompt_echo(text):
                continue
            if s.no_speech_prob > 0.85 and s.avg_logprob < -0.5:
                continue
            if s.compression_ratio > 2.4:
                continue
            out.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": text,
                        "avg_logprob": round(s.avg_logprob, 3), "no_speech_prob": round(s.no_speech_prob, 3)})
        text_joined = collapse_repeats(strip_credits(" ".join(o["text"] for o in out)))   # also across segments
        confidence = None
        if out:
            import math

            confidence = round(math.exp(sum(o["avg_logprob"] for o in out) / len(out)), 3)
        return text_joined, out, info, confidence

    def _run(self, audio, meta: dict) -> dict:
        with self.lock:
            cfg = dict(self.cfg)
        self._ensure_model(cfg)
        self.state = "busy"
        t0 = time.perf_counter()
        lang = meta.get("language") or cfg["language"]
        # [2026-12-13T23:25:00Z] Original:
        # task = meta.get("task") or cfg["task"]
        # if task == "translate" and cfg["model"] in NO_TRANSLATE_MODELS:
        #     task = "transcribe"
        if "translate_to" in meta:
            target = _norm_target(meta.get("translate_to"))
        elif meta.get("task") == "translate":
            target = "en"
        elif meta.get("task") == "transcribe":
            target = ""
        else:
            target = _norm_target(cfg.get("translate_to")) or ("en" if cfg.get("task") == "translate" else "")

        prompt = HAM_PROMPT if cfg["ham_prompt"] else None
        can_whisper_translate = cfg["model"] not in NO_TRANSLATE_MODELS
        translated_to = ""
        original_text = ""
        translation_error = ""
        task_used = "transcribe"

        def _mark_loading_translator():
            self.state = "loading_translator"

        if not target:
            text, out, info, confidence = self._run_whisper(audio, lang, "transcribe", prompt, cfg)
        elif target == "en":
            if _same_lang(lang, "en"):
                text, out, info, confidence = self._run_whisper(audio, "en", "transcribe", prompt, cfg)
            elif can_whisper_translate:
                task_used = "translate"
                text, out, info, confidence = self._run_whisper(audio, lang, "translate", prompt, cfg)
                if text and not _same_lang(info.language, "en"):
                    translated_to = "en"
            else:
                text, out, info, confidence = self._run_whisper(audio, lang, "transcribe", prompt, cfg)
                if text and not _same_lang(info.language, "en"):
                    original_text = text
                    try:
                        text = self.translator.translate(text, info.language, "en", cfg["threads"], on_loading=_mark_loading_translator)
                        translated_to = "en"
                        task_used = "translate"
                    except Exception as exc:
                        translation_error = str(exc)
        else:
            # Target is Portuguese (pt/pb) or another non-English language.
            if _same_lang(lang, target):
                text, out, info, confidence = self._run_whisper(audio, _lang_base(lang), "transcribe", prompt, cfg)
            else:
                text, out, info, confidence = self._run_whisper(audio, lang, "transcribe", prompt, cfg)
                src = info.language or ""
                if text and not _same_lang(src, target):
                    original_text = text
                    try:
                        if _same_lang(src, "en"):
                            text = self.translator.translate(text, "en", target, cfg["threads"], on_loading=_mark_loading_translator)
                        elif self.translator.has_direct_pair(src, target):
                            text = self.translator.translate(text, src, target, cfg["threads"], on_loading=_mark_loading_translator)
                        elif can_whisper_translate:
                            # Leverage Whisper for any of its 99 spoken languages -> English, then CTranslate2 en -> target
                            en_text, _, _, _ = self._run_whisper(audio, src, "translate", prompt, cfg)
                            if en_text:
                                text = self.translator.translate(en_text, "en", target, cfg["threads"], on_loading=_mark_loading_translator)
                        else:
                            text = self.translator.translate(text, src, target, cfg["threads"], on_loading=_mark_loading_translator)
                        translated_to = target
                        task_used = "translate"
                    except Exception as exc:
                        translation_error = str(exc)

        dt = time.perf_counter() - t0
        dur = len(audio) / SAMPLE_RATE
        self.done += 1
        self.busy_s += dt
        self.audio_s += dur
        self.state = "ready"
        return {
            "ok": True, "text": text, "original_text": original_text if translated_to else "",
            "segments": out,
            "language": info.language, "language_probability": round(float(info.language_probability), 3),
            "task": task_used, "translated_to": translated_to, "translation_error": translation_error,
            "confidence": confidence, "audio_s": round(dur, 2), "processing_s": round(dt, 2),
            "model": cfg["model"], "device": self.device_used, "meta": meta,
        }


ENGINE: Engine | None = None


class Handler(BaseHTTPRequestHandler):
    server_version = "SDRME-STT/" + VERSION

    def log_message(self, fmt, *args):  # quiet: the bridge console is shared
        pass

    def _send(self, code: int, obj: dict) -> None:
        body = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith("/status"):
            self._send(200, ENGINE.status())
        elif self.path.startswith("/check"):
            self._send(200, check_environment())
        else:
            self._send(404, {"ok": False, "error": "not found"})

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > int(MAX_SEGMENT_S * SAMPLE_RATE * 4) + 4096:
            self._send(413, {"ok": False, "error": "segment too long"})
            return
        body = self.rfile.read(n) if n > 0 else b""
        if self.path.startswith("/config"):
            try:
                patch = json.loads(body or b"{}")
            except ValueError:
                self._send(400, {"ok": False, "error": "bad JSON"})
                return
            self._send(200, {"ok": True, "config": ENGINE.configure(patch if isinstance(patch, dict) else {})})
        elif self.path.startswith("/transcribe"):
            import numpy as np

            try:
                meta = json.loads(self.headers.get("X-SDRME-Meta") or "{}")
            except ValueError:
                meta = {}
            if len(body) < 4 * SAMPLE_RATE // 4:
                self._send(400, {"ok": False, "error": "segment too short", "meta": meta})
                return
            audio = np.frombuffer(body[: len(body) // 4 * 4], dtype="<f4").astype(np.float32)
            audio = np.nan_to_num(audio, nan=0.0, posinf=0.0, neginf=0.0)
            peak = float(np.max(np.abs(audio))) if audio.size else 0.0
            if peak > 1e-6:
                audio = audio * (0.9 / peak)    # Whisper likes a full-scale input; AGC'd SSB can be quiet
            res = ENGINE.submit(audio, meta)
            self._send(res.pop("status", 200) if not res.get("ok") else 200, res)
        else:
            self._send(404, {"ok": False, "error": "not found"})


def transcribe_file(path: str, engine: Engine) -> None:
    import wave

    import numpy as np

    with wave.open(path, "rb") as w:
        rate, ch, width = w.getframerate(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(w.getnframes())
    if width != 2:
        raise SystemExit("--file needs a 16-bit PCM WAV")
    x = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    if rate != SAMPLE_RATE:
        t_new = np.arange(int(len(x) * SAMPLE_RATE / rate)) * (rate / SAMPLE_RATE)
        x = np.interp(t_new, np.arange(len(x)), x).astype(np.float32)
    peak = float(np.max(np.abs(x))) or 1.0
    print(json.dumps(engine.submit(x * (0.9 / peak), {"file": path}), indent=2))


def main() -> None:
    ap = argparse.ArgumentParser(description="SDRME_SDR local Whisper transcription engine")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8766)
    ap.add_argument("--threads", type=int, default=2, help="CPU threads for Whisper (default 2)")
    ap.add_argument("--model", default=None, help="model name or folder (default small)")
    ap.add_argument("--check", action="store_true", help="print what is installed (JSON) and exit")
    ap.add_argument("--download", metavar="MODEL", help="download a Whisper model into the model folder and exit")
    ap.add_argument(
        "--download-translate",
        metavar="LANG",
        help="download an offline translation model (e.g. pt for en->pt, pb for en->pb, or es:pt) and exit",
    )
    ap.add_argument("--file", metavar="WAV", help="transcribe a 16-bit WAV file and exit")
    args = ap.parse_args()

    if args.check:
        print(json.dumps(check_environment()))
        return
    if args.download:
        from faster_whisper import download_model

        path = download_model(args.download, cache_dir=default_model_dir())
        print(f"Model {args.download} is in {path}")
        return
    if args.download_translate:
        spec = args.download_translate.strip().lower()
        src, dst = spec.split(":", 1) if ":" in spec else ("en", spec)
        path = LocalTranslator().download_pair(src, dst)
        print(f"Translator {src}->{dst} is in {path}")
        return

    lower_process_priority()
    global ENGINE
    ENGINE = Engine(args.threads)
    if args.model:
        ENGINE.configure({"model": args.model})
    if args.file:
        transcribe_file(args.file, ENGINE)
        return

    if args.host not in ("127.0.0.1", "localhost", "::1"):
        raise SystemExit("The transcription engine only listens on this PC (127.0.0.1).")
    srv = ThreadingHTTPServer((args.host, args.port), Handler)
    srv.daemon_threads = True
    print(f"[STT] SDRME_SDR transcription engine {VERSION} on http://{args.host}:{args.port}", file=sys.stderr, flush=True)
    try:
        srv.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()

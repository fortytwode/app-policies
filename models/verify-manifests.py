#!/usr/bin/env python3
"""Check manifest structure and compatibility with the iPhone app file layouts."""

import json
from pathlib import Path
import re


DIRECTORY = Path(__file__).resolve().parent
SPEECH_FILES = {
    "chat_template.json", "config.json", "generation_config.json", "merges.txt",
    "model.safetensors", "model.safetensors.index.json", "preprocessor_config.json",
    "tokenizer_config.json", "vocab.json",
}
TEXT_FILES = {
    "chat_template.jinja", "config.json", "model.safetensors",
    "model.safetensors.index.json", "preprocessor_config.json", "processor_config.json",
    "tokenizer.json", "tokenizer_config.json", "video_preprocessor_config.json", "vocab.json",
}
REPOSITORY = r"[A-Za-z0-9][A-Za-z0-9_.-]{0,95}/[A-Za-z0-9][A-Za-z0-9_.-]{0,95}"
PINNED_SPEECH = "e1ebfc9b1881697d2cb125cb7a55ca039c82086f1604b4f55f612cf177291b3a"


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key!r}")
        result[key] = value
    return result


def read(path):
    payload = path.read_bytes()
    if len(payload) > 16_384:
        raise ValueError(f"{path}: manifest exceeds 16 KiB")
    return json.loads(payload, object_pairs_hook=unique_object)


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def validate_entry(entry, kind):
    require(set(entry) == {"source", "revision", "files"}, f"Unexpected fields in {kind}")
    source = entry["source"]
    bundled = source == "bundled"
    require((kind == "speech" and bundled) or re.fullmatch(REPOSITORY, source),
            f"Invalid {kind} source")
    if not bundled:
        require(".." not in source and "--" not in source and not source.endswith((".", "-")),
                f"Invalid {kind} repository")
    require(re.fullmatch(r"[a-f0-9]{40}", entry["revision"]), f"Invalid {kind} revision")
    expected = TEXT_FILES if kind == "text" else SPEECH_FILES
    valid_names = [expected | {"tokenizer.json"}] if kind == "speech" and bundled else [expected]
    if kind == "speech" and not bundled:
        valid_names.append(expected | {"tokenizer.json"})
    names = [item["name"] for item in entry["files"]]
    require(len(names) == len(set(names)) and set(names) in valid_names,
            f"Unexpected or duplicate {kind} file names")
    for item in entry["files"]:
        require(set(item) == {"name", "bytes", "sha256"}, "Unexpected file fields")
        require(re.fullmatch(r"[a-f0-9]{64}", item["sha256"]), f"Invalid {item['name']} hash")
        size = item["bytes"]
        if item["name"] == "model.safetensors":
            low, high = (2_000_000_000, 3_000_000_000) if kind == "speech" else (2_500_000_000, 3_500_000_000)
        else:
            low, high = 1, 32_000_000
        require(type(size) is int and low <= size <= high, f"Invalid {item['name']} size")
        if bundled and item["name"] == "model.safetensors":
            require(item["sha256"] == PINNED_SPEECH and entry["revision"] == PINNED_SPEECH[:40],
                    "Bundled speech entry must match curated step 32")


def validate(path):
    manifest = read(path)
    require(set(manifest) == {"version", "speech", "text"} and manifest["version"] == 1,
            f"Invalid shared manifest envelope: {path}")
    for kind in ("speech", "text"):
        validate_entry(manifest[kind], kind)
    print(f"Verified {path.relative_to(DIRECTORY)}")


if __name__ == "__main__":
    validate(DIRECTORY / "dictator-notetaker-v1.json")
    validate(DIRECTORY / "examples" / "dictator-notetaker-stock-speech-v1.json")

# Dictator and Notetaker model configuration

Both iPhone apps can read [dictator-notetaker-v1.json](dictator-notetaker-v1.json). Its two entries select speech recognition and text generation independently. The older Notetaker manifests remain available for installed clients.

The initial speech entry selects the curated step 32 checkpoint bundled with the matching app release. Its revision identifies the bundled weights by the first 40 characters of their SHA-256 digest. The public manifest contains file names, byte lengths and hashes. The checkpoint has no public download URL.

A downloadable entry uses a Hugging Face repository in `owner/name` form, an immutable 40-character commit revision, and SHA-256 and exact length for every listed file. The [stock speech example](examples/dictator-notetaker-stock-speech-v1.json) shows the compatible public Qwen3-ASR 1.7B 8-bit model. That repository supplies `vocab.json`, `merges.txt` and `tokenizer_config.json`. The app's MLX runtime derives `tokenizer.json` locally. The active text entry pins the same Qwen3.5 4B 4-bit MLX revision used by Dictator on Mac.

Run `python3 models/verify-manifests.py` from the repository root before changing the configuration. Validate proposed replacement weights in a matching app build before switching the live entry.

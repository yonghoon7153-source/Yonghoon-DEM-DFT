import unicodedata

SYM = "§°±²³¹½·Å×÷ΔΣαβδεθστ–—…′⁻₀₁₂₄₅₆ℹ→↔∈−∓√∥≈≠≡≤≥⏩①②③④⑤⑥⑦⑧⑨⑩⑫⑬ⓐ─▏▎▍▌▋▊▉█⚠⛔✅✓✗⟂⟨⟩"
print(f"SYM len={len(SYM)}, unique={len(set(SYM))}")
for ch in SYM:
    cat = unicodedata.category(ch)
    bidi = unicodedata.bidirectional(ch)
    eaw = unicodedata.east_asian_width(ch)
    name = unicodedata.name(ch, "?")
    if cat[0] in ("C", "Z", "M") or bidi in ("R", "AL", "RLE", "RLO", "LRE", "LRO", "PDF", "RLI", "LRI", "FSI", "PDI"):
        print(f"  FLAGGED: U+{ord(ch):04X} {ch} cat={cat} bidi={bidi} eaw={eaw} {name}")
print("--- All SYM chars ---")
for ch in SYM:
    print(f"  U+{ord(ch):04X} {ch}  cat={unicodedata.category(ch)} bidi={unicodedata.bidirectional(ch)} {unicodedata.name(ch, '?')}")

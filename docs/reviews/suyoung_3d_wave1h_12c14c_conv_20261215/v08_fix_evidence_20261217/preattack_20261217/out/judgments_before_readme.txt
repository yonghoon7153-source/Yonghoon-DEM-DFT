judgments fixed before reading the fixer README / commit bodies  (written at: see file mtime)
headline: CLI path new P1 = none ; direct API new P1 = none ; new P2 = none
(a) entry copy check value = consumed value: conditional - holds for record values (types by type(); str subclass -> plain text;
    non-plain dict / subclasses kept and refused by the walk first, calls []); not a snapshot (identity kept) -> caller-argument
    code (PathLike __fspath__, adopted_tools dict subclass .get) or another thread can change the record after the walk
    (F1/F2/F4 GO/OK where the given value is TECH) - identical in v0.7 (pre-existing, outside the declared caller-argument scope)
(b) top-level real type first: holds (calls [] for B9/B10/B11/B12/E8; classifier gets dict/None only, 40 values);
    classifier exception -> pair TECH + record: holds only through a patched classifier (unreachable otherwise)
(c) honest JSON record identity + same verdicts: holds (identity True for 4 eval + 4 binding inputs; 44 CLI cases byte-same)
(d) CLI outputs byte-same except version/sha lines: holds (44 own cases incl. 4 two-seed-tech cases + fixer harness 9 CLI scripts)
(e) plan sha 9854bf4d same: holds; v0.7 manifest refused by v0.8 CLI: holds but with manifest:manifest_tool_mismatch
    (+ run_stamp_tool_differs, t16_tool_not_adopted), NOT adopted_tools_not_running_tool:wave1h_tool_sha256 (A-11 code wrong, P3);
    argparse description still says v0.7 in v0.8 (P3); server block also checks manifest sha256 + "tool_version" (two layers)
(f) frozen 1G 2ed364ec / producers / server block: unchanged (git diff empty)
(g) DOC-1 (1) matches pipes rows (both versions same); (2) matches the walk; entry-copy cost not described (P3)
P3 list: unload docstring overclaim (Record with get: v0.7 OK word -> v0.8 MISSING); A-11 manifest code name; help text v0.7;
    A-11 enumeration lacks TECH->GO via own __str__ (B13, consistent with plain-text rule and CLI); copy-not-snapshot sentence;
    entry copy outside the pair net: looped DAG + RLIMIT_AS 300MB -> v0.7 returns pair TECH MemoryError, v0.8 raises MemoryError
    (no record); peak RSS 1.5-1.7x v0.7 on looped DAG; unit-test survivors M31 (net record reuse_binding_status) and M32
    (two-seed tech order; caught by CLI byte comparison only)

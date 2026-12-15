---
title: "DEM 03 2 단계 gbrlx010 (402147) 회수 블록 — EXIT 정지 뒤 잡 폴더를 저장소로 · 2026-12-15"
date: 2026-12-15
updated: 2026-12-15
tags: [dem, w_ad, grain-boundary, ibb, block, fetch]
status: 블록 준비 끝 · 가짜 HOME 시험 통과 · 아직 안 냄 (사용자가 잡이 큐에서 빠진 뒤 붙여넣는다)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: multi-source-primary
---

# DEM 03 2 단계 gbrlx010 (402147) 회수 블록

트랙 = W_ad (DEM-DFT) · DEM 요청 03 · 1저자 = 사용자. 허브 `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` §20 · §20-1 의 다음 걸음이에요.
사용자 결정 (12-15) = 카드 R1 다시 돌리기로 잇는다 — 그 명령 (`prepare --rerun --from <회수 폴더>`) 은 **끝난 잡 폴더가 저장소 안에 있어야** 돌아서, 먼저 이 블록으로 회수해요.

## 언제 · 무엇을

- **언제:** `exit_stop.log` 끝 줄 '결과: …' 가 나오고 (QE 가 멈추면 바로 · 늦어도 19:58) 잡 402147 이 `squeue` 에서 빠진 뒤. 큐에 남아 있으면 블록이 ① 에서 멈추고 아무것도 안 바꿔요 — 몇 분 뒤 다시 붙이면 돼요.
- **어디로:** `db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx010_402147/` · 브랜치 `claude/friendly-meitner-lldvar` (본 브랜치).
- **읽기만:** 잡 폴더 `~/work/ibb_jobs/gbrlx010_402147` · `~/work/wt_gbsep` (실행기 worktree) · 메인 저장소의 작업 폴더는 안 바꿔요.
- **새 worktree 는 파일을 안 풀어요:** 저장소 트리가 8.5 GB (그중 `litdb/figures` 7.7 GB) 라 `~/work/wt_fetch402147` 를 `--no-checkout` 으로 만들고 색인 (`read-tree`) 만 읽은 뒤 회수 폴더 하나만 더해 커밋해요.
  커밋 전에 '회수 폴더 밖 변경 0 · 더한 파일 수 = 회수 파일 수' 를 확인해요 (색인이 비면 저장소를 통째로 지우는 커밋이 되는 길을 막는다). push 가 되면 그 worktree 를 지워요.

## 블록이 하는 일

1. **끝남 확인** — `squeue` 에 402147 없음 (조회 실패도 멈춤) · `done.txt` = `RC=N WALL_S=S` 한 줄 · `STOPPED.txt` = `STOP 02_open_relax rc=N (…)` 한 줄 · N > 0 · N = done RC (QE 가 rc 0 으로 끝나면 실행기가 4 를 적고, 아니면 pw.x 값) ·
   잡 폴더 `SHA256SUMS` 가 `sha256sum -c` 통과 · 그 파일의 sha256 = 봉인 검수본 `efee2118…` (저장소 `db/inputs/dem_req03_gb_relax_2026_12_08/010_0.25/SHA256SUMS`).
2. **판정 한 줄 (멈추지 않음)** — `02_open_relax.out` 에 `Program stopped by user request` + `JOB DONE` 이면 `✅ EXIT 정지 확인`, 아니면 `⚠ EXIT 정지가 아니다` (그래도 회수 — 판단은 판독 뒤) ·
   남은 `*.EXIT` 가 있으면 경고 (회수에서 빼고 지우지 않는다) · `exit_stop.log` 의 '결과:' 줄을 보여 준다.
3. **새 worktree** — 메인 저장소에서 `fetch` → `~/work/wt_fetch402147` (전 회 실패로 남은 것은 지우고 새로 · 이 저장소 worktree 가 아닌 폴더면 멈춤) ·
   origin 의 `010_0.25/SHA256SUMS` = 잡 폴더 것 (`cmp`) · 목적 폴더가 origin 에 이미 있으면 멈춤 (덮지 않는다).
4. **복사 · 가림 · 검사** — 잡 폴더 맨 위의 보통 파일만 (`tmp_*` · `pseudo_local` · `exit_stop.lock` 은 폴더라 안 가져가고 `*.EXIT` 는 뺀다 · `exit_stop.log` 는 가져간다 · 뺀 것은 이름을 찍고 `collect_402147.txt` 에 적는다) ·
   한 파일 50 MiB 넘으면 멈춤 (잡 폴더가 링크여도 안에서 잰다) · `$HOME` (과 실제 경로) → `~` · 홈 경로 · 계정 이름 (`$USER` 낱말) · IPv4 꼴이 남으면 멈춤 (파일:줄만 찍는다) ·
   덧붙임 둘: `sacct_402147.txt` (`sacct -j 402147 -P -o JobID,JobName,State,ExitCode,Elapsed,Start,End` · 못 읽으면 빼고 계속) · `collect_402147.txt` (판정 · done · STOPPED · 봉인 · 지금 `~/work/pseudo` 대 `PSEUDO_SHA256` · 남은 EXIT · 뺀 것) ·
   `RAW_SHA256SUMS` 만들고 `sha256sum -c`.
5. **커밋 → push (마지막 줄)** — push 가 되면 같은 줄에서 임시 worktree 를 지우고 `✅ 회수 push 끝` 을 찍는다. 인증을 물으면 입력 (그 줄 뒤에 다른 줄 없음).

- 원본 (가림 전) sha256 은 안 남겨요 — 가린 파일의 원본 해시는 계정 이름을 맞혀 보는 데 쓸 수 있어서요.
- 가짜 HOME 시험: `tools/wad/test_gbrlx010_fetch_block.sh` (블록은 이 파일의 첫 `bash` 울타리에서 그대로 읽는다 · `--mutate` = 검사를 하나씩 끄면 빨개지는지) ·
  끝-끝 시험: `tools/wad/test_gbrlx010_rerun_e2e.sh` (진짜 실행기 + 가짜 pw.x 로 만든 잡 폴더를 이 블록으로 회수 → `read --relax` · `prepare --rerun`).

## 성공하면 화면

```text
== ① 잡 402147 끝남 · …
  ✓ 큐에 없음 · done RC=4 · STOPPED rc=4 · 봉인 efee2118… 일치 (sha256sum -c 통과)
== ② 판정 — EXIT 로 섰나 …
  ✅ EXIT 정지 확인 — 'Program stopped by user request' + JOB DONE · BFGS 줄 N
  exit_stop.log: [… KST] 결과: stopped · 멈춤 문구 있음 · EXIT 먹음 · .bfgs 있음 … rc 0
== ③ 새 worktree …
  판 <hash> <메시지>
== ④ 복사 …
  뺀 것 (d = 폴더): tmp_02_open_relax(d)
  ✓ 파일 N 개 · 합 X MB · 홈 경로 가린 파일 K 개 · 누출 0 · RAW_SHA256SUMS 통과 · PP 지금 ok
== ⑤ 커밋 … — 아래 git push (인증을 물으면 입력 · 이 줄 뒤엔 아무 줄도 없음)
  커밋 <hash> DEM 03 stage 2: 402147 gbrlx010 job folder raw …
✅ 회수 push 끝 · 임시 worktree 지움 — 이 세션에 '회수 끝' 이라고 알려 주세요
```

멈추면 `⛔ …` 한 줄 (까닭) 과 `⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (push 안 함 …)` 가 나와요. 그 두 줄을 이 세션에 붙여 주세요.

## ⚠ 회수 뒤 바로 알아야 할 것 — 402147 은 옛 실행기로 돌았다

- 402147 은 12-09 19:55 제출 때 고정한 실행기 `f39bac4b…` (그 시점 §19 블록의 sha256 · 74c1bb9c2 판 · 228 줄) 로 돌았어요. 지금 저장소 실행기 (`a2c302fd…`) 가 쓰는 `<tag>.receipt` · `<tag>.postcheck` · `pseudo_local/` 을 **안 써요** (PP 는 `~/work/pseudo` 를 그대로).
- 그래서 회수 폴더에는 그 셋이 없어요. 끝-끝 시험 (`tools/wad/test_gbrlx010_rerun_e2e.sh` — 이 실행기를 git 이력에서 꺼내 가짜 pw.x 로 돌린 폴더 → 이 블록 → 실제 CLI) 결과:
  · `read --relax` = rc 0 · 01 R1 통과 · 02 R1 못 넘음 (bfgs converged 없음 · 마지막 SCF 미수렴) · W_sep_relax 없음 · 실행기 상태 stopped.
  · `prepare --rerun --tag 02_open_relax` = rc 2 · 아무 파일도 안 씀 · 문구 그대로:
    `멈춤 — 02_open_relax: 실패 단계 사후 입력/PP 무결성 검증 미확보 (실패 단계 사후 입력/PP 검증 증명(02_open_relax.postcheck) 없음) — 실패 단계 좌표/첫 SCF 승계 보류 (파일 안 씀)`
  · 진단 (임시 사본에만 손으로 만든 postcheck): 그 하나만 더하면 통과 (rc 0 · mixing_beta 0.1 · prefix/outdir `02_open_relax_r1` · 마지막 다 쓰인 좌표 · 01 옮겨 옴) — 가짜 폴더에서는 그것 말고 막는 게 없었어요.
    ⛔ 실물 회수 폴더에 postcheck 를 손으로 만들어 넣지 않아요 (사후 무결성 게이트를 우회하는 위조 증명). 받는 길은 검수 코드 쪽에서 정해요.
- 회수는 그대로 해요 (자료가 있어야 무엇을 고칠지 정한다). `sacct_402147.txt` · `collect_402147.txt` 의 'PSEUDO_NOW' 는 옛 실행기 부모를 받는 길을 정할 때 쓸 재료예요.
- ⚠ **다음 회수 (r1 · 현행 실행기 잡) 에 이 블록을 그대로 쓰면 안 돼요.** 현행 실행기는 PP 를 `<잡 폴더>/pseudo_local` (절대 경로) 로 읽어 `.out` 에 홈 경로가 찍히고,
  `<tag>.receipt` · `<tag>.postcheck` 의 `OUT_SHA256` 은 **가림 전** `.out` 의 sha256 이에요 — 가리면 결속이 깨져 `OUT_SHA256 불일치` 로 거부돼요 (끝-끝 시험 ④ '발견' 칸이 재현).
  402147 (옛 실행기 · 영수증 없음) 에는 해당이 없어요.

```bash
set +H
# 검사용 · run 아님 — 402147 (gbrlx010 · 010_0.25) 이 끝난 뒤 잡 폴더 회수 → 홈 경로 가림 → 새 worktree (파일은 안 풂) 에서 claude/friendly-meitner-lldvar 커밋 · push · 잡 폴더 · ~/work/wt_gbsep 는 읽기만
B=claude/friendly-meitner-lldvar; MAIN=$HOME/work/Yonghoon-DEM-DFT; J=402147; JD=$HOME/work/ibb_jobs/gbrlx010_402147; W=$HOME/work/wt_fetch402147
I=db/inputs/dem_req03_gb_relax_2026_12_08/010_0.25; DST=db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx010_402147; EXP=efee2118a967ad469458b16ddb2471f75319c78e24861f177ad49c0f100afe8a; CAP=52428800
{ ( TMP=$(mktemp -d) && trap 'rm -rf "$TMP"' EXIT && G=$TMP/g && mkdir "$G" && HP=$(cd "$HOME" && pwd -P) && U=${USER:-$(id -un)} \
 && echo "== ① 잡 $J 끝남 · done.txt · STOPPED.txt 한 줄 (STOP 02_open_relax rc=N · N>0 = done RC) · 잡 폴더 봉인 (efee2118…)" \
 && { SQ=$(squeue -u "$U" -h -o "%i") || { echo "⛔ squeue 조회 실패 — 잡이 끝났는지 모른다 (잠시 뒤 다시)"; false; }; } \
 && { ! printf '%s\n' "$SQ" | grep -qx "$J" || { echo "⛔ 잡 $J 이 아직 큐에 있다 — 큐에서 빠진 뒤 다시"; false; }; } \
 && { [ -d "$JD" ] || { echo "⛔ 잡 폴더 없음: ~/work/ibb_jobs/gbrlx010_402147"; false; }; } \
 && { [ -s "$JD/done.txt" ] || { echo "⛔ done.txt 없음 — 실행기가 끝을 안 적었다"; false; }; } \
 && { DRC=$(sed -nE 's/^RC=([0-9]+) WALL_S=[0-9]+$/\1/p' "$JD/done.txt") || true; } \
 && { [ "$(grep -c . "$JD/done.txt")" = 1 ] && [ -n "$DRC" ] || { echo "⛔ done.txt 가 'RC=N WALL_S=S' 한 줄이 아니다: $(head -c 80 "$JD/done.txt")"; false; }; } \
 && { SRC_RC=$(sed -nE 's/^STOP 02_open_relax rc=([0-9]+) .*$/\1/p' "$JD/STOPPED.txt" 2>/dev/null) || true; } \
 && { [ "$(grep -c . "$JD/STOPPED.txt" 2>/dev/null)" = 1 ] && [ -n "$SRC_RC" ] && [ "$SRC_RC" -gt 0 ] && [ "$SRC_RC" = "$DRC" ] || { echo "⛔ STOPPED.txt 가 'STOP 02_open_relax rc=N (…)' 한 줄 (N>0 · done RC=$DRC 와 같음) 이 아니다: $(head -c 100 "$JD/STOPPED.txt" 2>/dev/null)"; false; }; } \
 && { ( cd "$JD" && sha256sum -c --quiet SHA256SUMS ) || { echo "⛔ 잡 폴더 입력이 봉인 (SHA256SUMS) 과 다르다"; false; }; } \
 && { [ "$(sha256sum < "$JD/SHA256SUMS" | cut -c1-64)" = "$EXP" ] || { echo "⛔ 잡 폴더 SHA256SUMS ≠ 봉인 검수본 efee2118…"; false; }; } \
 && echo "  ✓ 큐에 없음 · done RC=$DRC · STOPPED rc=$SRC_RC · 봉인 efee2118… 일치 (sha256sum -c 통과)" \
 && echo "== ② 판정 — EXIT 로 섰나 (02_open_relax.out 끝 · 남은 EXIT · exit_stop.log) · 판정이 어떻든 회수는 한다" \
 && if grep -aq 'Program stopped by user request' "$JD/02_open_relax.out" 2>/dev/null && grep -aq 'JOB DONE' "$JD/02_open_relax.out"; then VK=EXIT_STOP; V="✅ EXIT 정지 확인 — 'Program stopped by user request' + JOB DONE"; else VK=NOT_EXIT_STOP; V="⚠ EXIT 정지가 아니다 — 02_open_relax.out 에 멈춤 문구 또는 JOB DONE 이 없다 (그래도 회수 · 판단은 판독 뒤)"; fi \
 && echo "  $V · BFGS 줄 $(grep -ac 'number of bfgs steps' "$JD/02_open_relax.out" 2>/dev/null)" \
 && { X=$(cd "$JD" && find . -maxdepth 2 -name '*.EXIT' -printf '%P ' 2>/dev/null); [ -z "$X" ] || echo "  ⚠ 남은 EXIT 파일: $X(QE 가 안 먹었다 · 회수에서 빼고 지우지 않는다)"; } \
 && { [ ! -s "$JD/exit_stop.log" ] || echo "  exit_stop.log: $(grep -a '결과:' "$JD/exit_stop.log" | tail -1 | cut -c1-170)"; } \
 && echo "== ③ 새 worktree ~/work/wt_fetch402147 (파일은 안 풂 · 색인만) ← $B 끝 · origin 봉인 대조 · 목적 폴더 없음" \
 && git -C "$MAIN" fetch -q origin "$B" \
 && { [ ! -e "$W" ] || git -C "$MAIN" worktree remove --force "$W" || { echo "⛔ ~/work/wt_fetch402147 가 있는데 이 저장소의 worktree 가 아니다 — 안 건드린다"; false; }; } \
 && git -C "$MAIN" worktree prune && git -C "$MAIN" worktree add -q --no-checkout --detach "$W" FETCH_HEAD && git -C "$W" read-tree HEAD \
 && git --no-pager -C "$W" log -1 --format='  판 %h %s' | cut -c1-90 \
 && { git -C "$W" show "HEAD:$I/SHA256SUMS" | cmp -s - "$JD/SHA256SUMS" || { echo "⛔ origin 의 $I/SHA256SUMS 가 잡 폴더 것과 다르다"; false; }; } \
 && { ! git -C "$W" cat-file -e "HEAD:$DST" 2>/dev/null || { echo "⛔ $DST 가 origin 에 이미 있다 — 덮지 않는다"; false; }; } \
 && echo "== ④ 복사 (tmp_* · pseudo_local · exit_stop.lock = 폴더 · *.EXIT 는 뺌) · 한 파일 ≤ 50 MiB · 홈 경로 가림 · 누출 검사 · RAW_SHA256SUMS" \
 && { BIG=$(cd "$JD" && find . -maxdepth 1 -type f ! -name '*.EXIT' -size +"$CAP"c -printf '%f(%s B) '); [ -z "$BIG" ] || { echo "⛔ $CAP B 를 넘는 파일 — 저장소에 안 올린다: $BIG"; false; }; } \
 && for f in 01_gb_relax.out 02_open_relax.out chain.log gpumem.csv node.txt r0_gate.txt PSEUDO_SHA256 exit_stop.log; do [ -f "$JD/$f" ] || echo "  ⚠ 없음: $f (그래도 회수)"; done \
 && SK=$(cd "$JD" && find . -mindepth 1 -maxdepth 1 \( ! -type f -o -name '*.EXIT' \) -printf '%f(%y)\n' | LC_ALL=C sort | tr '\n' ' ') && echo "  뺀 것 (d = 폴더): ${SK:-없음}" \
 && if [ ${#HP} -gt ${#HOME} ]; then A1=$HP; A2=$HOME; else A1=$HOME; A2=$HP; fi \
 && E1=$(printf '%s\n' "$A1" | sed -e 's/[]\/$*.^[]/\\&/g') && E2=$(printf '%s\n' "$A2" | sed -e 's/[]\/$*.^[]/\\&/g') \
 && N=0 && K=0 && for f in $(cd "$JD" && find . -maxdepth 1 -type f ! -name '*.EXIT' ! -name 'tmp_*' -printf '%f\n' | LC_ALL=C sort); do
      sed -e "s#$E1#~#g" -e "s#$E2#~#g" "$JD/$f" > "$G/$f" || exit 1; N=$((N+1)); cmp -s "$JD/$f" "$G/$f" || K=$((K+1))
    done \
 && { sacct -j "$J" -P -o JobID,JobName,State,ExitCode,Elapsed,Start,End > "$G/sacct_402147.txt" 2>/dev/null && [ -s "$G/sacct_402147.txt" ] || { rm -f "$G/sacct_402147.txt"; echo "  ⚠ sacct 못 읽음 — 빼고 회수"; }; } \
 && { if ( cd "$HOME/work/pseudo" && sha256sum -c --quiet "$JD/PSEUDO_SHA256" ) >/dev/null 2>&1; then PPV=ok; else PPV=bad; fi; } \
 && printf '%s\n' "JOB=$J gbrlx010 · 010_0.25 · 회수 $(date -u +%FT%TZ)" "VERDICT=$VK" "DONE=$(head -1 "$JD/done.txt")" "STOPPED=$(head -1 "$JD/STOPPED.txt")" "SEAL=SHA256SUMS sha256 $EXP · sha256sum -c 통과" "PSEUDO_NOW=$PPV (~/work/pseudo · PSEUDO_SHA256 · 회수 시각)" "EXIT_LEFT=${X:-없음}" "SKIPPED=${SK:-없음}" > "$G/collect_402147.txt" \
 && IPRE='(^|[^0-9.])((25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9]?[0-9])\.){3}(25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9]?[0-9])($|[^0-9.])' \
 && { ! grep -rlF -e "$HOME" -e "$HP" "$G" >/dev/null || { echo "⛔ 홈 경로가 남았다: $(cd "$G" && grep -rlF -e "$HOME" -e "$HP" . | tr '\n' ' ')"; false; }; } \
 && { ! grep -rlwF -- "$U" "$G" >/dev/null || { echo "⛔ 계정 이름 (낱말) 이 남았다 (파일:줄 $(cd "$G" && grep -rnwF -- "$U" . | cut -d: -f1,2 | head -5 | tr '\n' ' '))"; false; }; } \
 && { ! grep -rlE "$IPRE" "$G" >/dev/null || { echo "⛔ IP 주소 꼴이 있다 (파일:줄 $(cd "$G" && grep -rnE "$IPRE" . | cut -d: -f1,2 | head -5 | tr '\n' ' '))"; false; }; } \
 && ( cd "$G" && find . -maxdepth 1 -type f -printf '%f\n' | LC_ALL=C sort | xargs -d '\n' sha256sum > "$TMP/RAW" && mv "$TMP/RAW" RAW_SHA256SUMS && sha256sum -c --quiet RAW_SHA256SUMS ) \
 && echo "  ✓ 파일 $N 개 (+ sacct · collect · RAW_SHA256SUMS) · 합 $(du -sk "$G" | awk '{printf "%.1f", $1/1024}') MB · 홈 경로 가린 파일 $K 개 · 누출 0 · RAW_SHA256SUMS 통과 · PP 지금 $PPV" \
 && echo "== ⑤ 커밋 ($B · 회수 폴더 하나만 더함) — 아래 git push (인증을 물으면 입력 · 이 줄 뒤엔 아무 줄도 없음)" \
 && mkdir -p "$W/$DST" && cp -r "$G/." "$W/$DST/" && git -C "$W" add -f -- "$DST" \
 && { [ -z "$(git -C "$W" diff --cached --name-status HEAD | awk -v d="$DST/" '!($1 == "A" && index($2, d) == 1)')" ] && [ "$(git -C "$W" diff --cached --name-only HEAD | grep -c .)" = "$(find "$G" -type f | grep -c .)" ] || { echo "⛔ 커밋이 회수 폴더 밖을 건드리거나 파일 수가 다르다 (색인 이상) — 멈춘다"; false; }; } \
 && git -C "$W" -c user.name=ibb -c user.email=ibb@localhost commit -q -m "DEM 03 stage 2: 402147 gbrlx010 job folder raw (02_open_relax STOP, home path redacted)" \
 && git --no-pager -C "$W" log -1 --format='  커밋 %h %s' | cut -c1-100
) || { echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (push 안 함 · 잡 폴더 · ~/work/wt_gbsep 는 그대로)"; false; }; } && git -C "$W" push origin HEAD:refs/heads/$B && git -C "$MAIN" worktree remove --force "$W" && echo "✅ 회수 push 끝 · 임시 worktree 지움 — 이 세션에 '회수 끝' 이라고 알려 주세요"
```

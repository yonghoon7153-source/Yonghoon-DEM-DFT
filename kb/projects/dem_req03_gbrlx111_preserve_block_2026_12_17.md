---
title: "DEM 03 2 단계 — 111 (412183) 현장 원본 보존 블록 (ibb · 전송 없음 · GM 판정 (i) 앞 단계)"
date: 2026-12-17
updated: 2026-12-17
tags: [dem, w_ad, grain-boundary, ibb, block, preserve, review]
status: 블록 · 가짜 HOME 시험 통과 — 111 이 큐를 떠난 뒤 사용자가 붙인다 (회수 · 전송은 고친 회수 블록이 나온 뒤)
kind: project
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: prescriptive
evidenceScope: single-source
---

# 111 (412183) 현장 원본 보존 — ibb

트랙 = W_ad (DEM-DFT) · DEM 요청문 03 2 단계 · 1저자 = 사용자.
Codex GM (12-17) 판정 (i): *"회수 v2 — 현재 자동 push NO-GO · 111 현장 사본은 먼저 보존하셔도 됩니다"* (`kb/reviews/codex_GM_reply_dem03_gl_fix_bundle_2026_12_17.md` · 처분표 `claude_GM_reconcile_…`).
회수 v2 는 누출 검사 (P1-1) · 가림 전 PP 신원 (P1-2) · 최종 커밋 바이트 (P2) 를 고친 뒤에 쓴다 — 그 사이 잡 폴더가 바뀌거나 지워져도 되돌릴 수 있게 **ibb 안에만** 묶어 둔다.

- **언제**: 412183 이 `squeue` 에서 빠진 뒤 (끝났든 멈췄든). 큐에 있으면 ① 에서 멈추고 아무것도 안 만들어요.
- **하는 일**: 잡 폴더 `~/work/ibb_jobs/gbrlx111_412183` 의 맨 위 보통 파일 전부 (`.in` · `.out` · `.err` · 영수증 · 사후 검사 · 로그 · `*.EXIT` 포함) + `pseudo_local/` 파일을 tar 하나로 묶어
  `~/work/preserve/gbrlx111_412183_<UTC 시각>.tar` 에 두고, 같은 이름의 `.tar.sha256` (묶음 지문) 과 `.files` (파일마다 sha256) 를 남겨요. 셋 다 읽기 전용 (0444) · 폴더 0700.
- **안 하는 것**: 전송 (git · scp) 없음 · 잡 폴더는 안 바꿔요 · `tmp_*` 같은 계산 폴더 (파동함수) 는 빼고 이름만 화면에 적어요 · 이미 보존한 묶음이 있으면 덮어쓰지 않고 멈춰요.
- **CPU**: 묶기 · 지문만 (보존용 · run 아님 · 몇 초 · 파일 크기에 따라 길어야 몇 분).

```bash
set +H; echo "ibb — 111 현장 원본 보존: 보존용 (잡 폴더 맨 위 파일 + pseudo_local 을 묶고 지문 · 전송 없음 · run 아님 · 몇 초)"
N=gbrlx111; J=412183; JD=$HOME/work/ibb_jobs/${N}_$J; PV=$HOME/work/preserve; U=$(id -un)
( echo "== ① 잡 $J 이 큐를 떠났나 (squeue 조회 성공 · 그 번호 없음) · 잡 폴더 · 이미 보존했나" \
 && { SQ=$(squeue -u "$U" -h -o "%i") || { echo "⛔ squeue 조회 실패 — 잡이 끝났는지 모른다 (잠시 뒤 다시)"; false; }; } \
 && { case $'\n'"$SQ"$'\n' in *$'\n'"$J"$'\n'*) echo "⛔ 잡 $J 이 아직 큐에 있다 — 큐에서 빠진 뒤 다시"; false;; esac; } \
 && { [ -d "$JD" ] && [ ! -L "$JD" ] || { echo "⛔ 잡 폴더가 없다 (또는 링크다): ~/work/ibb_jobs/${N}_$J"; false; }; } \
 && { E=$(cd "$PV" 2>/dev/null && ls -d ${N}_${J}_*.tar 2>/dev/null); [ -z "$E" ] || { echo "⛔ 이미 보존했다 — ~/work/preserve/$E (덮어쓰지 않는다)"; false; }; } \
 && { sacct -n -X -j $J -o JobID,JobName,State,ExitCode,Elapsed -P 2>/dev/null | head -2 | sed 's/^/  sacct /'; true; } \
 && echo "== ② 묶을 것 — 맨 위 보통 파일 전부 + pseudo_local/ 파일 (계산 폴더는 빼고 이름만)" \
 && TS=$(date -u +%Y%m%dT%H%M%SZ) && T=$PV/${N}_${J}_$TS \
 && mkdir -p "$PV" && chmod 700 "$PV" \
 && L=$(cd "$JD" && { find . -mindepth 1 -maxdepth 1 -type f -printf '%P\n'; if [ -d pseudo_local ] && [ ! -L pseudo_local ]; then find pseudo_local -type f; fi; } | LC_ALL=C sort) \
 && { [ -n "$L" ] || { echo "⛔ 묶을 파일이 없다"; false; }; } \
 && SK=$(cd "$JD" && find . -mindepth 1 -maxdepth 1 ! -type f ! -name pseudo_local -printf '%f(%y) ') \
 && echo "  파일 $(printf '%s\n' "$L" | wc -l) 개 · 뺀 것: ${SK:-없음}" \
 && echo "== ③ 묶기 · 지문 — ~/work/preserve/${N}_${J}_$TS.tar (+ .tar.sha256 · 파일마다 sha256 .files) · 읽기 전용" \
 && printf '%s\n' "$L" > "$T.list" \
 && ( cd "$JD" && xargs -d '\n' sha256sum < "$T.list" ) > "$T.files" \
 && tar -cf "$T.tar" -C "$JD" --no-recursion -T "$T.list" \
 && ( cd "$PV" && sha256sum "${N}_${J}_$TS.tar" > "${N}_${J}_$TS.tar.sha256" ) \
 && { [ "$(tar -tf "$T.tar" | wc -l)" = "$(wc -l < "$T.list")" ] || { echo "⛔ 묶음 안 파일 수가 목록과 다르다"; false; }; } \
 && { ( cd "$JD" && sha256sum -c --quiet "$T.files" ) || { echo "⛔ 묶는 동안 잡 폴더 파일이 바뀌었다"; false; }; } \
 && rm -f "$T.list" && chmod 0444 "$T.tar" "$T.tar.sha256" "$T.files" \
 && echo "  ✓ 묶음 $(du -h "$T.tar" | cut -f1) · tar sha256 $(cut -c1-16 "$T.tar.sha256")… · 파일 지문 대조 통과 · 읽기 전용" \
 && echo "== 끝 — 보존만 했어요 (전송 없음 · 잡 폴더는 그대로) · 회수는 고친 회수 블록이 나온 뒤" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (보존 안 함 또는 덜 함 — 이 화면을 보내 주세요)"
```

- 화면: `== ①` … `== 끝` 과 `✓ 묶음 … · tar sha256 <앞 16 자>…` 한 줄. 이 앞 16 자는 회수 때 같은 묶음인지 대조하는 데 써요 (`kb/open_items.md` 에 적어요).
- 멈춤 자리: 큐에 아직 있음 · squeue 조회 실패 · 잡 폴더 없음 · 이미 보존함 · 묶음 수 다름 · 묶는 동안 파일 바뀜. 덜 만든 파일 (`.files` · `.list`) 이 남으면 다시 붙이기 전에 그 이름을 보내 주세요 (지우지 않아요).

## 시험 — `tools/wad/test_gbrlx111_preserve_block.sh` (가짜 HOME)

이 문서의 첫 `bash` 울타리를 그대로 꺼내 가짜 HOME (가짜 `squeue` · `sacct` · 잡 폴더 · `pseudo_local` · `tmp_*`) 에서 돌려요.
양성: 묶음 · 지문 · 파일 목록 · 읽기 전용 · `tmp_*` 빠짐 · 잡 폴더 그대로. 음성: 큐에 있음 · squeue 실패 · 잡 폴더 없음 · 잡 폴더가 링크 · 이미 보존함 (그대로 둠).

## 못 본 것

- 진짜 ibb 의 Slurm 출력 꼴 · tar 판 (`--no-recursion` · `-T` 는 tar 1.26 에도 있다) · 잡 폴더의 실제 크기.

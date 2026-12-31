# 붙이는 법 — 수영 3D 단계 ③ 덧붙임 · 실제 입도의 전해질

> `DEVELOPMENT_DATA_ONLY` · `physics_result: false`.  무엇을 왜 돌리나 = 같은 폴더의 `registration_draft.md`.  ✅ 1저자 GO = 2026-12-31 16:08 KST (*"둘 다 권고대로"*).
> 서버에 들어가기 · 붙이기 · 파일 옮기기는 1저자만 한다.  `<포트>` · `<계정>` · `<주소>` · `<저장소>` 는 빈칸이다 — 리포에 적지 않는다.
> 지문 (저장소 이름을 채우기 전) — `block3b.txt` md5 `406c6cd8fc85a926be8e86f2382ee9b1` · `plan.json` sha256 `4a747d1cb5be9791917fe8c6f083b06a0df05752a59ab747ff81e53a6f88ed35` · 코드를 받는 커밋 `96a2fbfa922152dc3f98cbd409b54ed9935e1ac7`

1. `block3b.txt` 를 **통째로** 붙인다 (첫 줄 `set +H`).  점검만 한다 → 끝에 **✅ 점검 모두 통과**.  `⛔` 가 있으면 그 줄이 까닭이다.
2. 낸다 (카드 하나 · 둘이면 끝에 `2`):
   ```
   bash ~/suyoung3d_stage3b_sizes_20261231/s3b_tool.sh start
   ```
   런 둘 = 카드 하나로 11 시간쯤, 둘이면 6 시간쯤 [추정].  끊긴 뒤에도 같은 줄이다 (멈춘 데서 이어 간다).
3. 본다 (Ctrl-C 로 나온다):
   ```
   watch -n 60 bash ~/suyoung3d_stage3b_sizes_20261231/s3b_tool.sh status
   ```
   `읽은 것` 에 런마다 안쪽 기공과 R(100) · R(200) 이, 둘 다 끝나면 `지금까지의 뜻` 에 등록 초안 §3 의 표 가운데 어느 줄인지가 나온다.
4. 끝나면 묶고, 내 컴퓨터로 가져와 세션에 올린다:
   ```
   bash ~/suyoung3d_stage3b_sizes_20261231/s3b_tool.sh collect
   scp -P <포트> <계정>@<주소>:~/suyoung3d_stage3b_sizes_20261231/stage3b_return.tgz .
   ```
- 우리 잡만 멈추기 = `… s3b_tool.sh stop` (도는 것은 상태를 저장하고 끝난다).  다른 잡은 건드리지 않는다.
- (세션) 실행기가 바뀌면: 커밋 → `python3 scripts/make_suyoung_3d_stage3b_block.py --commit HEAD` → 다시 커밋.  블록이 읽는 커밋이 공개 저장소에 올라가 있어야 한다.  저장소 이름을 채운 블록을 채팅으로 드린다.

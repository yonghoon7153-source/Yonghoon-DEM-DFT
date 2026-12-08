REIL C4-A 구현 — RES-IF1 착수 전 필수 읽기 전용 확인 도구의 기록 (원장 §150 · 정정 기록 덧붙임 2026-12-07 · 원장 §148 · §149)

도구: bms-balancing/scripts/reil_c4a_env_gate.py (21,268 B · sha256 ad0e38d5678067f71c7f3d9db4347ed9ecdc626483e4ba6a3686f3f1d4caa4f9)
모든 실행: 시스템 /usr/bin/python3.11 -I -B · stdlib 만 · venv / pip 실행 0. 자체 시험 · 변이 증명은 합성 사본만 쓴다 (실환경을 읽지 않음).

기록 순서
1. RED — red_gate_skeleton.py (몸통 없는 골격) 에 red_selftest_env_gate.py (그때의 자체 시험) 를 돌림 → red_selftest.json · .stdout.log · .stderr.log : 0 / 43 통과.
2. 구현 뒤 dev1 변이 증명 — dev1_gate.py · dev1_selftest_env_gate.py · dev1_mutation_env_gate.py → dev1_mutation.json · 로그 : 대조군 통과 · 28 / 32 잡힘 · 무효 1.
   찾은 빈 곳: 무효 ['M:recset'] (여러 줄 문장의 이어지는 줄에 표지) · 살아남음 ['M:unlisted-links', 'M:xmode', 'M:xmode-open'] (디렉터리 링크 사례 없음 · x 모드 두 겹이 서로를 가림).
3. 고침 — 도구: REC_SET 판정을 한 줄로 · 검사 안의 TOOL_ERROR 는 rc 3. 자체 시험: G34 (site-packages 의 디렉터리 링크) · C04 에 '계획을 만들지 않음' 확인 · C07 (보고서 쓰기 x 모드).
4. 최종 — green_selftest.json · 로그 : 45 / 45 통과 · mutation_final.json · 로그 : 대조군 통과 · 32 / 32 잡힘 · 무효 0.
   (최종 실행의 임시 폴더 = 세션 스크래치 c4a_dev/tmp · RED · dev1 은 시스템 /tmp · 둘 다 실행 끝에 지움)
5. 실환경 읽기 확인 0 회차 — real_check_0.json · .stdout.log · .stderr.log · .rc.txt · .start_utc.txt : rc 0 · 14.569 s · 대상 8 모두 같음 ·
   해시 행 7,657 = 09a · 해시 없는 행 5,707 · 읽은 바이트 334,320,440 · RECORD 밖 0 / 0 · 봉인 11 ·
   uname 6.18.44-fc-v1300 · 부팅 2026-12-08T00:47:55.000+00:00. 이것은 b1 직전 확인이 아니다 (b1 · b2 · c 는 각자 직전에 따로 부른다).

파일 (크기 · sha256)
  dev1_gate.py  21,053  610b89b117a0ef65563221ec6c1651e86bc5b838915a96925a24cb315fcd04ec
  dev1_mutation.json  8,970  0901ab4baaddd92b3aad946da4e2a34abe02876a91f4a62b5718e0a5ffde93e3
  dev1_mutation.stderr.log  0  e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  dev1_mutation.stdout.log  2,417  db4cced485b312439c8bdd1ebe0c2856050c28cb20efd6b8165a57b8d67fb095
  dev1_mutation_env_gate.py  5,117  5eaa76f548e40b950ebba5179846698ac17c01fa2caaf66921f64d9207c30884
  dev1_selftest_env_gate.py  23,303  afc02130d7994d989e8bccaad4023bee5b2895b36a6fa378f5327112d36eebb6
  green_selftest.json  6,423  dfbf35a36d2654b52f1751325a7218f7eaee7fbb9f960a7efe9e41dab87a2f56
  green_selftest.stderr.log  326  042df7b4d0a1e9e89ea719d55c31d5fe97c2e28fc3f7724bab959585e5076da4
  green_selftest.stdout.log  4,383  7e2f23b6336e177c30feb0b9711131106ba6f8aba70ae9216f83b3ca7c16a6f1
  mutation_env_gate.py  5,117  5eaa76f548e40b950ebba5179846698ac17c01fa2caaf66921f64d9207c30884
  mutation_final.json  9,030  83ee7053fe3dd0a9fef9561d5723bc1097fd4a29c21303b4cdf234a36a53bbb7
  mutation_final.stderr.log  0  e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  mutation_final.stdout.log  2,441  ad85df6d65bcac4757549999d4dab3be41782773e835551c33325f09d0c00823
  real_check_0.json  3,847  a6d54685b893a41b448a1be04eab97ae3a4e26ab34d4ae7f1e7a1739b52ac263
  real_check_0.rc.txt  5  d7e7288938f92ed593a7ddbe0f31b0befb2af4c3de1c8957800f0d7cfc5f1284
  real_check_0.start_utc.txt  21  85bc374bdb28f49c63c34ca9570a1a9cc3708236df9dee9ea8b7f63f609e17e3
  real_check_0.stderr.log  0  e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  real_check_0.stdout.log  313  967475b51ef104c72f434ef1fd3cf3d9977e4120f2acbef158c754a636a0fd90
  red_gate_skeleton.py  507  cf4a7a4a2a425f7d7dd8615961c54fee8c817415baf60b7f486b41f48fb104d2
  red_selftest.json  6,325  bd59535760b19ff0d07f7dca0b2d4528161ddbed577098b08f718275d82af247
  red_selftest.stderr.log  0  e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  red_selftest.stdout.log  3,590  f90dbc6c4a5ed4b40893b3954c7ca2c9ca18a0e64655277a9495ddfab19a893d
  red_selftest_env_gate.py  23,303  afc02130d7994d989e8bccaad4023bee5b2895b36a6fa378f5327112d36eebb6
  selftest_env_gate.py  24,634  952eb565ff1454cc89b9ecca5549af3430aeb0a8c5cdc092450b898f431762ec

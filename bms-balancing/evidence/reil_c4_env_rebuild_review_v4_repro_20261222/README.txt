REIL-C4ENV-REBUILD-v4 회신 지적의 주 세션 재현 (2026-12-22 · 원장 §197)

무엇: 두 창 회신 (reviews/review_reil_c4_env_rebuild_v4_20261221/{codex,agy}/) 의 새 지적이 우리 v4 코드에서 실제로 일어나는지 본 기록.
      재구축 실행이 아니다 (venv · pip 설치 · 내려받기 · precheck 를 진짜 경로에서 부르지 않음 · 옛 경로 SP0 를 만들지 않음). 검토자가 준 코드는 없고 실행하지도 않았다.
어떻게: run_all.sh 가 두 스크립트를 한 번씩 돌린다 (/usr/bin/python3.11 -I -B · 임시 폴더만 · 끝나면 지움 · 진짜 저장소는 읽기만). 앞뒤 HEAD · index · status 줄 수 · SP0 는 meta.txt
      (status 1 줄 = 그때 아직 커밋하지 않은 회신 폴더).

repro_cg.py → repro_cg.out.txt   v4 실행기 · 하네스의 고치지 않은 사본 (sha 는 출력 첫 줄 · meta.txt) + v4 근거 폴더의 시험 틀 sandbox_lib.py
  CG-B1 (a)  파일을 가리키는 추적 env 13 이름 → 하네스 precheck 한 번: 7 이름이 그 파일에 쓰고 rc 0 (6 이름은 이 명령들에서 쓸 것이 없어 그대로)
  CG-B1 (b)  GIT_* 가 없어도 전역 설정의 trace2.*Target 이면 같다
  CG-B1 (c)  core.fsmonitor 의 프로그램은 precheck 에서, reference-transaction · post-index-change 훅은 run 에서 불린다
  CG-B2      대체 커밋이 있으면 rc 0 · ok 참인데 실제 부모 대비 E2 밖 파일이 하나 들어간다 · 대체 없는 대조는 E2 만
  CG-IF1 (a) 관측 실패 + 마지막 기록 쓰기 실패 → stderr 는 "맞춤 끝남" 만 (관측하지 못했다는 말은 STOP.json 에만)
  CG-IF1 (b) 상한에서 끊긴 run + 바깥 반환 쓰기 실패 → 하네스가 예외로 끝나고 손 확인 안내가 나오지 않는다 (시험은 함수로 부르므로 rc 칸이 예외다 · 실제 프로세스면 traceback + rc 1)
git_env_probe.py → git_env_probe.out.txt   임시 저장소만 (D 의 앞 줄은 v4 실행기의 child_env 함수만 부른다)
  A  접붙임 파일 · 대체 ref 가 조상 판정 · 파일 읽기를 바꾼다 (agy 의 CG-N1)
  B  고정한 git 환경 (GIT_* 0 + 추적 · 대체 끔 + 훅 · fsmonitor 끔) 이면 출력 0 B · 원래 객체로 읽음 · 서명은 그대로 — 다음 판의 고침 방향을 확인한 것이지 고친 것이 아니다
  C  .git/info/grafts 는 B 의 값만으로 꺼지지 않는다 (/dev/null 로 돌리면 꺼지지만 안내문이 stderr 에 남는다) → 다음 판은 파일이 있으면 거부하는 쪽이 깔끔하다
  D  SSLKEYLOGFILE 은 실행기의 자식 env 거르기를 지나고, pip 24.0 은 TLS 문맥을 만들기만 해도 그 파일에 쓴다 (네트워크 0 · 확인에 쓴 python 은 3.13 — 재구축의 3.11 이 아님 · pip 판은 같음)
  E  commit-tree -S 의 서명 임시 파일은 TMPDIR 에 생긴다 (없는 폴더면 서명 실패)

한계: 다음 판의 등록 재현 시험 (고치기 전 RED) 이 아니다 — 그것은 v5 근거 폴더에서 따로 한다. 지금 컨테이너에는 위 조건이 하나도 없다 (이름만 읽어 확인 · 원장 §197).

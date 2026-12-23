REIL-C4ENV-REBUILD-v5 회신 지적의 주 세션 확인 (2026-12-23 · 원장 §201)

무엇: 두 창 회신 (reviews/review_reil_c4_env_rebuild_v5_20261222/{codex,agy}/) 의 지적은 모두 "우리 글 (요청서 v5 · 시험 README · 원장 §199) 이 코드나 기록보다 넓게 적혔다" 는 것이다.
      그 말이 맞는지, 그 자리에서 v5 코드가 실제로 어떻게 움직이는지 샌드박스에서 본 기록. 재구축 실행이 아니다 (venv · pip · 내려받기 · 설치 0 · 진짜 경로의 precheck · run 을 부르지 않음 ·
      옛 경로 SP0 를 만들지 않음). 검토자가 준 코드는 없고 실행하지도 않았다. 코드의 결함을 찾은 기록이 아니다 — 고칠 것은 글이다.
어떻게: run_all.sh 가 repro_ch.py 를 한 번 돌린다 (/usr/bin/python3.11 -I -B · 임시 폴더만 · 끝나면 지움 · 진짜 저장소는 읽기만 · 약 21 s). v5 실행기 · 하네스의 고치지 않은 사본 (sha 는 출력 첫 줄 · meta.txt)
      + v5 근거 폴더의 시험 틀 sandbox_lib.py. 앞뒤 HEAD · index · status 줄 수 · SP0 는 meta.txt.

repro_ch.out.txt 의 칸
  CH-IF1 (1)  요청서의 작업트리 사본만 바뀌면 precheck rc 0 · 문제 0 (status 줄 수 1 만 적힘) · run rc 0 (커밋은 E2 뿐). 같은 변경을 스테이지했거나 하네스 · 보호 파일이면 rc 2.
  CH-IF1 (2)  같은 커밋의 다른 가지로 HEAD 를 옮기는 때 다섯 — S10 의 시작은 가지가 바뀐 것을 보지 못한다 (HEAD 값이 같다). 그대로 두면 게시 직전 대조가 막고 (게시 0), 그 앞에서 되돌리면 정상 게시,
              update-ref 바로 앞이면 게시됨 + 맞춤 생략 + rc 1 (T105 꼴), 맞춤 바로 앞이면 게시됨 + 맞춤 rc 0 + E2 차이 61 + rc 1, 마지막 관측 뒤면 rc 0 — 마지막 것은 도구가 모르고
              요청서 §E-3 6 의 손 대조 (새 커밋 = 가지 값 = HEAD · 출력의 '사람_확인_sha_일치') 만 가린다.
  CH-IF1 (3)  저장소 설정의 칸 하나씩: filter.*.clean · filter.*.process · diff.*.textconv 는 rc 2 · filter.*.smudge · filter.*.required · diff.*.command 는 거부하지 않는다 (실행기의 git 은 부르지 않는 것들).
  CH-IF2 (a)  11_after_commit.json 을 다 쓴 뒤 마지막 로그 한 줄만 실패 → 온전한 ok=true 기록과 rc 1 이 함께 있다.
  CH-IF2 (b) (c)  하네스를 진짜 프로세스로 불러 종료 상태를 봄 (샌드박스 cfg · 가짜 실행기 rc 0): 요약 줄만 실패하면 종료 상태 120 인데 바깥 기록은 rc 0 · 손 확인 안내 없음. 바깥 기록까지 실패하면 120 이고 그 파일이 없다.
  CH-IF2 (d)  real_index_staged_after 의 세 꼴 — 목록 · null (관측 실패) · 키 없음 (관측까지 가지 않음).
  CH-N1       v5 근거 폴더의 실행 기록 9 개에 시작 HEAD 만 있고 끝 HEAD 줄은 없다 · README §9 의 sha256 은 앞 12 자리. reflog 로는 그 사이 HEAD 이동 0 (이 컨테이너에만 있는 기록).
  CH-N2       실행기의 git 호출 76 가운데 73 이 시스템 · 사용자 설정을 닫고, 셋 (config commit.gpgsign · commit-tree · update-ref) 만 연다. S4 의 두 명령은 -B 가 있다.

한계: 단계는 모두 가짜 명령이고, 전환 · 쓰기 실패는 가짜 git · 가짜 출력으로 만든 것이다 (그 순간을 정해 넣으려고). (b) (c) 의 실행기는 rc 0 만 돌려주는 가짜다 — 보려는 것이 하네스의 끝이기 때문. 등록 합성 시험 (279 사례) 을 바꾸거나 더하지 않는다.

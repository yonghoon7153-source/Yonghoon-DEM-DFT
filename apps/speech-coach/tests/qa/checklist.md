# 품질 v2 검증

Chromium, Python Playwright, Pillow와 axe-core가 있는 별도 빈 작업 폴더에서 실행한다. 미리보기 포트 4173만 사용한다. 음성 재생 검사는 서버에 일반 코칭 문구를 요청한다. 새 브라우저 컨텍스트를 쓰고 카메라와 마이크는 가상 장치로 제한한다.

- [ ] 빌드와 단위 테스트를 통과하고 응답 헤더와 index.html SHA-256 앞 12자가 일치한다.
- [ ] 홈에서 처음 안내 닫기, 첫 미션에서 열린 팁의 포커스, 자막과 음성 버튼을 확인한다.
- [ ] 연습 준비에서 대본을 비우고 주제와 난이도를 정한다. 대상 청중과 재킷이 일치한다.
- [ ] 권한 거부 후 재시도와 수동 연습, 음성 서버 503 후 자막, 오프라인 안내와 재연결을 확인한다.
- [ ] 카메라와 수동 연습에서 질문 받기, 답변 끝, 종료를 확인한다. 수동은 저장과 미저장을 구분하고 회당 2분 전후의 달력·연속 일수와 전체 횟수를 확인한다.
- [ ] 침묵 시 측정을 멈추고 코칭을 듣는다. 재개 후 결과의 주제와 관련 팁을 확인한다.
- [ ] 속도, 군말, 누락, 마무리, 칭찬을 모의 입력으로 구분한다. 실제 음성 인식 정확도는 실기기로 별도 확인한다.
- [ ] 홈과 준비, 결과에서 재생 중 입 변화와 종료 후 기본 미소, 준비와 실전의 의상과 상체, 반복 터치의 웃음 한계와 삐짐 완화를 확인한다.
- [ ] 기록, 팁북, 설정과 위 네 화면에서 axe 검사, 키보드 이동, 320px 글자 확대와 움직임 감소를 확인한다.
- [ ] 실제 iOS VoiceOver, Android TalkBack, 느린 회선과 저사양 단말은 기기별 별도 승인 전에 확인한다.

```sh
python3 routes.py b normal
python3 touch.py b normal single repeat
python3 assert_frames.py
python3 audit.py new
python3 recovery.py
python3 more.py
python3 layout.py test
python3 silence.py
python3 contexts.py
python3 features.py
python3 auto.py
python3 ax.py post
python3 wardrobe.py
python3 bench.py
```

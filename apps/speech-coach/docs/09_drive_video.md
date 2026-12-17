# 리허설 랩의 Google Drive 저장과 복구

**운영 경로**　[설정](../src/components/DrivePanel.tsx)의 계정 선택과 승인 뒤에만 [Google 어댑터](../src/lib/googleDrive.ts)를 사용한다. 공개용 클라이언트 ID가 없으면 기기에 그대로 보관한다. [운영 설정](../README.md)에서 등록 방법을 확인한다.

## 저장할 파일 고르기

**저장과 측정의 범위**　현재 카메라를 켜면 MediaPipe가 기기에서 눈·얼굴과 자세를 분석한다. [설치한 Tasks Vision 1.4.0의 개인정보 안내](https://www.npmjs.com/package/@mediapipe/tasks-vision/v/1.4.0#privacy-notice)에 따르면 입력 영상은 기기에서 처리하며 성능·사용량 통계는 Google로 전송한다. 브라우저 받아쓰기는 별도의 음성 인식 서버를 이용할 수 있다. 둘 다 설정에서 끌 수 있다. 이 설정과 영상 업로드 동의는 분리한다.

1. 설정·연습 준비 화면에서 대본을 쓴다. 기기에 저장하고 필요할 때만 Drive 복사를 누른다. 기록 → 연습 리포트에서는 리포트·추천 대본·녹화·녹음 중 보낼 자료를 고른다. 외부 영상의 경우 분석 결과만 남긴다.
2. 전송 전 계정·개수·크기·포함 정보를 확인한다. [기기 녹화 저장소](../src/lib/videoStore.ts)에 보관한 파일은 끊겼던 구간별로 전송한다. 대본은 30,000자까지, 문서 하나는 1 MiB까지다. 리포트 JSON에는 측정 수치·영역별 점수·코칭 메모가 들어가며 전사·질의응답·원본 미디어는 빠진다.
3. 설정에서 목록을 새로고침하고 필요한 파일을 열어 본다. 대본만 현재 편집기에 복원할 수 있다. 기존 대본이 있으면 다시 확인한다. 리포트는 읽기 전용이라 연습 횟수나 친밀도에 영향을 주지 않는다. 녹음·영상은 앱 안에서 재생하거나 원본을 내려받는다.

## 최소 권한과 개인정보

- 사용자 조작 시 Google Identity Services로 `https://www.googleapis.com/auth/drive.file`만 요청한다. 앱에서 만든 동영상의 생성·조회·휴지통 이동과 파일 ID 예약, 잔여 용량 조회에 충분하다. 전체 Drive 열람, 공유 링크, 공개 권한, 연락처는 사용하지 않는다. 최초 버전은 내 드라이브 루트에 새 파일을 만든다. 공유 폴더의 권한 상속을 피한다.
- 브라우저용 공개 client ID를 사용한다. 비밀키·리프레시 토큰을 프런트엔드에 두지 않는다. 액세스 토큰과 resumable 세션 URI는 어댑터 메모리에만 두고 로그·분석·오류 본문·로컬 내보내기에서 제외한다. 탭이 닫히면 다음 사용자 실행에서 동일 계정 확인 후 재개한다. 백그라운드 전송을 보장하지 않는다.
- 계정 식별자는 로컬 무작위 값과 해시해 별칭으로 저장한다. 로그인한 탭에서 확인용으로만 계정 이메일을 표시한다. 계정 전환 시 이전 대기열은 숨기고 전송을 중지한다. 로그아웃은 탭의 인증을 닫고, 연결 해제는 Google에 권한 철회도 요청한다.
- [저장 형식](../src/lib/driveFiles.ts)은 UUID 앞에 `practice`, `audio`, `report`, `script`를 붙인다. 개인 이름이나 주제를 파일명에 쓰지 않는다. 비공개 앱 속성에는 `schema=1`, `uploadId=<UUID>`만 둔다. 파일 본문은 일반 Drive 파일이며 암호화 보관을 별도로 제공하지 않는다.

## 메타데이터와 오프라인 큐

| 위치 | 필드와 원칙 |
|---|---|
| 기존 기기 저장 | `SessionRecord.video`와 `VideoMeta`를 유지한다. 원본을 큐에 복제하지 않는다. |
| [작업 저장소](../src/lib/driveJobs.ts) | 계정 별칭·작업 ID·원본 참조·크기·형식·SHA-256·승인 시각·재시도 횟수·상태를 저장한다. 수정 가능한 대본·리포트는 전송 승인 시점의 바이트를 보관하다 검증 후 없앤다. |
| 원격 확인 | 식별자, `size`, `sha256Checksum`, 휴지통 여부, 앱 전용 uploadId를 확인한 뒤에만 저장 완료로 표시한다. 체크섬이 누락되거나 값이 다르면 재확인 상태로 보류한다. |
| 상태 | queued → uploading → saved. retry에는 다음 시각·재개 방식을, paused에는 사유를 둔다. 취소하면 행을 삭제해 늦은 응답의 쓰기를 차단한다. |

[워커](../src/lib/driveHash.worker.ts)는 1 MiB씩 원본 해시를 계산한다. `files.generateIds`로 받은 ID를 업로드 전에 기록한다. 탭끼리 IndexedDB 임대를 확인해 한 전송자만 작업한다. [대기열](../src/lib/drive.ts)은 온라인 복귀·앱 복귀·같은 계정 재연결 시에만 재개한다. 탭을 닫으면 백그라운드 업로드가 계속되지 않는다. 다음 연결에서는 기존 ID부터 조회하고, 업로드 주소가 사라졌으면 기존 ID로 처음부터 보낸다.

## 재개할 수 있는 업로드

1. `about.get(fields=storageQuota(limit,usage))`로 전체 사용량을 본다. int64 문자열은 BigInt로 비교한다. 한도가 없으면 미확인으로 표시한다. 공간 부족 시 자동 삭제 없이 정지한다. 실제 API의 용량 오류가 우선한다.
2. `POST https://www.googleapis.com/upload/drive/v3/files?uploadType=resumable`에 예약한 id, 허용한 메타데이터, X-Upload-Content-Type과 X-Upload-Content-Length를 보낸다. 반환된 Location은 신뢰할 수 있는 Google HTTPS 주소인지 확인하고 어댑터에만 둔다. 수명은 약 일주일이다.
3. 기본 8 MiB씩 순차 PUT한다. 마지막을 제외하고 256 KiB 배수다. `Blob.slice(start, endExclusive)`와 `Content-Range: bytes start-(endExclusive-1)/total`을 일치시킨다. 브라우저에서 Content-Length는 전송 계층이 설정한다.
4. 308은 미완료다. 응답 Range의 마지막 번호에 1을 더한 위치부터 보낸다. 헤더가 없으면 0부터다. 보낸 양을 수신 확인량으로 추정하지 않는다. 잘못된 범위·완료 크기의 308은 상태 재조회 후 멈춘다. CORS로 Range 또는 Location을 읽지 못하면 조용히 반복하지 않는다.
5. 통신 중단·시간 초과·5xx 뒤에는 세션에 본문 없는 PUT과 `Content-Range: bytes */total`로 수신 상태를 확인한다. 200/201 뒤에도 `files.get`으로 원격 사본을 검증한다. URI 유실·만료·세션 404/410·409 충돌 때는 기존 ID를 먼저 조회한다. 같은 사본이 있으면 완료로 복구한다. 없다고 안전하게 확인된 경우에만 같은 예약 ID로 새 세션을 연다. 접근 권한 불명, 휴지통, 내용 충돌이면 자동 재생성하지 않는다.

| 상황 | 복구 |
|---|---|
| 연결 끊김·408·5xx | 백오프 후 상태 확인. 오프라인 대기에는 횟수를 쓰지 않는다. |
| 429·403 rateLimitExceeded 또는 userRateLimitExceeded | Retry-After를 하한으로 두고 백오프한다. 4xx로 끝난 세션은 기존 ID 확인 후 재시작한다. |
| 401·403 권한 오류·조직 제한 | 인증 또는 권한 확인을 기다린다. 범위를 자동 확대하지 않는다. |
| 403 storageQuotaExceeded | 로컬 사본 유지, 공간 확보 후 사용자가 재개한다. |
| 그 외 4xx·무결성 오류 | 원인을 표시하고 멈춘다. 무한 재시도는 없다. |

재시도는 첫 실패 후 1·2·4·8·16·32초에 각 0~1초의 난수를 더해 최대 6회다. 새 세션을 열어도 작업 단위의 한도를 유지한다. 사용자가 취소할 때는 AbortSignal과 작업 세대를 함께 확인한다.

## 용량과 삭제

- Drive 저장 성공을 이유로 로컬 원본을 지우지 않는다. 600 MiB 보관 한도를 넘겨 오래된 녹화가 정리되면 대기 전송을 중단하고 원본 누락으로 표시한다. 원격 사본은 유지된다.
- 기록 삭제·기기 초기화 때는 연계된 큐 작업도 취소하고 관련 로컬 Blob·메타데이터를 지운다. 원격 사본은 별도로 ‘Drive 휴지통으로 이동’을 확인받는다. 계정·파일 ID·소유·uploadId를 다시 확인한 뒤 `files.update(trashed=true)`를 쓴다. 전체 휴지통 비우기와 영구 삭제는 지원하지 않는다. 휴지통은 즉시 용량을 돌려주지 않을 수 있다.
- 이미 전송한 바이트는 대기 취소로 회수할 수 없다. 마지막 응답 직전에 취소했다면 목록을 새로고침해 사본 유무를 확인한다. PC 심층 리뷰에 따로 보낸 사본은 별도로 삭제해야 한다.

## 검증 범위

[전송 테스트](../tests/driveTransfer.test.ts)는 중단·재시도·중복·무결성·개인정보 제외를, [브라우저 테스트](../tests/cloud.browser.cjs)는 모의 Google 응답으로 승인 범위와 저장·복원·계정 전환·휴지통을 확인한다. 실계정의 동의 화면과 실제 `Location`·`Range` 헤더 노출은 OAuth 설정 뒤 확인해야 한다.

공식 자료 (2026-12-17 확인) · [최소 범위](https://developers.google.com/workspace/drive/api/guides/api-specific-auth) · [재개 업로드](https://developers.google.com/workspace/drive/api/guides/manage-uploads) · [ID 예약과 중복 방지](https://developers.google.com/workspace/drive/api/guides/create-file) · [공간 조회](https://developers.google.com/workspace/drive/api/reference/rest/v3/about/get) · [오류 복구](https://developers.google.com/workspace/drive/api/guides/handle-errors) · [속성](https://developers.google.com/workspace/drive/api/guides/properties) · [파일 필드](https://developers.google.com/workspace/drive/api/reference/rest/v3/files) · [휴지통](https://developers.google.com/workspace/drive/api/guides/delete)

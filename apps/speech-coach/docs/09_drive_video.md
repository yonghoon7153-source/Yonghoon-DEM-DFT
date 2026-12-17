# 연습 영상의 Google Drive 저장 설계

**현재 상태**　설계와 [TypeScript 경계](../src/lib/driveVideo.ts)만 있다. 기본 목적지는 기기다. 계정 연결, 계정 조회, 동의 화면, 작업 큐, 원격 전송, 삭제를 실행하는 코드는 없다.

## 기존 경로를 보존하는 방법

**저장과 측정의 범위**　현재 카메라를 켜면 MediaPipe가 기기에서 얼굴 방향을 분석한다. [설치한 Tasks Vision 1.4.0의 개인정보 안내](https://www.npmjs.com/package/@mediapipe/tasks-vision/v/1.4.0#privacy-notice)에 따르면 입력 영상은 기기에서 처리하며 성능·사용량 통계는 Google로 전송한다. 브라우저 받아쓰기는 별도의 음성 인식 서버를 이용할 수 있다. 둘 다 설정에서 끌 수 있다. 이 설정과 영상 업로드 동의는 분리한다.

1. [Live](../src/screens/Live.tsx)가 측정을 마치면 기존 [videoStore](../src/lib/videoStore.ts)가 IndexedDB의 `rehearsal-lab-video/videos`에 Blob을 저장한다. 로컬 한도는 [loop](../src/lib/loop.ts)의 600 MiB다. 저장에 실패하거나 마이크만 쓴 세션이면 영상 백업을 제안하지 않는다. 영상 트랙 여부를 먼저 기록한다.
2. 이후 [기록 화면](../src/screens/History.tsx)에 영상별 ‘내 Drive에 복사’를 추가한다. 동의 전에 목적지 계정·파일 용량·녹화에 포함된 얼굴과 음성을 안내한다. 계정 연결과 해당 영상 전송을 각각 선택받는다. 기존 ‘피드백 받기’의 [브리지](../src/lib/loopSync.ts)와 완전히 독립시킨다. `videoSentAt`은 그 브리지 전송에만 쓴다.
3. 원격 저장 모듈은 `getVideo(key)`로 로컬 원본을 읽고 `DriveVideoPort`에 조각만 건넨다. 로컬 저장·리포트·점수 처리를 원격 작업 때문에 기다리지 않는다. 파일이 없으면 ‘원본 없음’으로 멈춘다. 취소·오류·동의 철회 시 기존 로컬 사본을 유지한다.

## 최소 권한과 개인정보

- 사용자 조작 시 Google Identity Services로 `https://www.googleapis.com/auth/drive.file`만 요청한다. 앱에서 만든 동영상의 생성·조회·휴지통 이동과 파일 ID 예약, 잔여 용량 조회에 충분하다. 전체 Drive 열람, 공유 링크, 공개 권한, 연락처는 사용하지 않는다. 최초 버전은 내 드라이브 루트에 새 파일을 만든다. 공유 폴더의 권한 상속을 피한다.
- 브라우저용 공개 client ID를 사용한다. 비밀키·리프레시 토큰을 프런트엔드에 두지 않는다. 액세스 토큰과 resumable 세션 URI는 어댑터 메모리에만 두고 로그·분석·오류 본문·로컬 내보내기에서 제외한다. 탭이 닫히면 다음 사용자 실행에서 동일 계정 확인 후 재개한다. 백그라운드 전송을 보장하지 않는다.
- 계정 구분은 동의 후 확인한 Drive 사용자 식별자를 이 기기의 임의 별칭 `accountRef`로 대응한다. 바뀐 계정으로 기존 작업을 이어 보내지 않는다. 이름·이메일은 큐 키로 쓰지 않는다. 로그아웃 시 현재 요청을 취소하고 세션 URI를 폐기한다. 연결 해제 시 권한을 철회하고 대기를 중지한다.
- 원격 파일명은 `practice-<UUID>.webm` 또는 `.mp4`다. `appProperties`에는 문자열 `schema=1`과 `uploadId=<UUID>`만 둔다. 이는 검색용 속성이다. 암호화 저장소로 취급하지 않는다. 이름·발표 제목·날짜·받아쓰기·화면 캡처·점수·질의응답·관계 정보는 제외한다. 영상 자체에는 민감한 내용이 포함될 수 있다.

## 메타데이터와 오프라인 큐

| 위치 | 필드와 원칙 |
|---|---|
| 기존 기기 저장 | `SessionRecord.video`와 `VideoMeta`를 유지한다. 원본을 큐에 복제하지 않는다. |
| 별도 IndexedDB 작업 저장소 | `DriveJobV1`의 버전, 임의 작업 ID, 계정 별칭, 원본 참조(key·bytes·at·mime), SHA-256, 승인 시각, 재시도 횟수, 상태를 저장한다. 계정·원본 키의 유일 인덱스로 중복 클릭을 막는다. |
| 원격 확인 | 식별자, `size`, `sha256Checksum`, 휴지통 여부, 앱 전용 uploadId를 확인한 뒤에만 저장 완료로 표시한다. 체크섬이 누락되거나 값이 다르면 재확인 상태로 보류한다. |
| 작업 상태 | queued → uploading → saved. retry에는 예약 시각과 복구 방식을 둔다. paused는 로그인·공간·권한·원본·무결성·재시도 한도·정책의 이유를 갖는다. 취소 시 cancelled로 남겨 늦은 응답을 무시한다. |

원본의 SHA-256은 워커에서 조각 단위로 계산한다. 성공 응답을 잃어도 같은 파일로 복구할 수 있도록 `files.generateIds`로 만든 Drive 파일 ID를 **업로드 시작 전** 작업에 먼저 저장한다. 작업 하나에 전송자는 하나다. 탭 간에는 Web Locks 또는 IndexedDB의 만료되는 임대로 중복 실행을 방지한다. 오프라인이면 기존에 승인한 일만 대기한다. 앱 재개·온라인 복귀 시 원본 크기·해시·계정·동의를 다시 확인한다.

## 재개할 수 있는 업로드

1. `about.get(fields=storageQuota(limit,usage))`로 전체 사용량을 본다. int64 문자열은 BigInt로 비교한다. 한도가 없으면 미확인으로 표시한다. 공간 부족 시 자동 삭제 없이 정지한다. 실제 API의 용량 오류가 우선한다.
2. `POST https://www.googleapis.com/upload/drive/v3/files?uploadType=resumable`에 예약한 id, 허용한 메타데이터, X-Upload-Content-Type과 X-Upload-Content-Length를 보낸다. 반환된 Location은 신뢰할 수 있는 Google HTTPS 주소인지 확인하고 어댑터에만 둔다. 수명은 약 일주일이다.
3. 기본 8 MiB씩 순차 PUT한다. 마지막을 제외하고 256 KiB 배수다. `Blob.slice(start, endExclusive)`와 `Content-Range: bytes start-(endExclusive-1)/total`을 일치시킨다. 브라우저에서 Content-Length는 전송 계층이 설정한다.
4. 308은 미완료다. 응답 Range의 마지막 번호에 1을 더한 위치부터 보낸다. 헤더가 없으면 0부터다. 보낸 양을 수신 확인량으로 추정하지 않는다. 잘못된 범위·완료 크기의 308은 상태 재조회 후 멈춘다. CORS로 Range 또는 Location을 읽지 못하면 조용히 반복하지 않는다. 실제 원점에서 헤더 노출을 검증한 뒤 기능을 켠다.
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

- 서버 저장 성공으로 로컬 원본을 지우지 않는다. 향후 큐 연결 전에는 로컬 정리 후보에서 미전송 영상을 보호하거나, 기존 600 MiB 정책으로 사라진 작업을 즉시 missingLocal로 바꿔야 한다. 첫 버전은 후자를 적용한다. 오래된 로컬 파일 정리가 원격 사본에 영향을 주지 않는다.
- 기록 삭제·기기 초기화 때는 연계된 큐 작업도 취소하고 관련 로컬 Blob·메타데이터를 지운다. 원격 사본은 별도로 ‘Drive 휴지통으로 이동’을 확인받는다. 계정·파일 ID·소유·uploadId를 다시 확인한 뒤 `files.update(trashed=true)`를 쓴다. 전체 휴지통 비우기와 영구 삭제는 지원하지 않는다. 휴지통은 즉시 용량을 돌려주지 않을 수 있다.
- 전송 직후 취소된 경우 이미 원격 파일이 있을 수 있다. 상태를 알려 사용자가 직접 정리할 수 있게 한다. 브리지로 사용자가 따로 보낸 사본은 각각 별도 삭제 대상이다.

## 붙이기 전 확인

미리보기에서 실제 계정으로 전송하지 않는다. 다음 구현 때 전용 시험 계정으로 권한 거부·계정 전환·중간 단절·2개 탭·마지막 응답 유실·헤더 접근·기기 초기화·파일 삭제를 확인한 뒤 활성화한다. 현재 [테스트](../tests/driveVideo.test.ts)는 정책과 데이터 형식만 검증한다.

공식 자료 (2026-12-17 확인) · [최소 범위](https://developers.google.com/workspace/drive/api/guides/api-specific-auth) · [재개 업로드](https://developers.google.com/workspace/drive/api/guides/manage-uploads) · [ID 예약과 중복 방지](https://developers.google.com/workspace/drive/api/guides/create-file) · [공간 조회](https://developers.google.com/workspace/drive/api/reference/rest/v3/about/get) · [오류 복구](https://developers.google.com/workspace/drive/api/guides/handle-errors) · [속성](https://developers.google.com/workspace/drive/api/guides/properties) · [파일 필드](https://developers.google.com/workspace/drive/api/reference/rest/v3/files) · [휴지통](https://developers.google.com/workspace/drive/api/guides/delete)

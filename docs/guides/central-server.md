---
title: central server
created: 2026-08-21
updated: 2026-08-24
type: guide
tags: [tooling, workflow, data, backup]
sources: [docs/adr/0011-central-instance-for-data.md, tools/backup.py, tools/bml]
confidence: high
explored: false
verificationStatus: unverified
---

# 한 대를 중추 서버로 쓰기

데이터를 여러 노트북에 복제하지 않는다. **한 대만 워크벤치를 띄우고 나머지는
브라우저로 접속한다.** 그러면 동기화라는 단계 자체가 없어진다 — 올린 `.wrd` 는
이미 그 서버의 디스크에 있고, 모두가 같은 데이터베이스를 본다 (ADR 0011).

git 은 **코드**를 옮기는 도구다. 데이터는 git 으로 옮기지 않는다 — 이유는
ADR 0011 에 적어 뒀다 (요약: `.wrd` 하나가 20 MB 이고 git 은 모든 판본을
영구히 보관한다).

## 중추 서버가 될 기계에서 (한 번)

늘 켜 두는 기계를 고른다. 실험실 PC 가 가장 좋다.

```bash
# 1. 데이터를 둘 곳을 만든다.  외장 드라이브를 쓰면 노트북 수명과 분리된다.
mkdir -p /mnt/e/bml-data          # WSL 에서 Windows 의 E: 드라이브

# 2. 이 기계의 설정.  .bml/ 는 git 에 올라가지 않으므로 여기 적은 것은
#    이 기계에만 남는다.
bml data /mnt/e/bml-data          # 데이터가 어디 있는지
bml host open                     # 다른 기계가 이 서버를 보게

# 3. 띄운다
bml
```

세 설정은 모두 `.bml/env` 의 한 줄이다. **그 파일을 통째로 덮어쓰지 않는다** —
`cat > .bml/env` 나 `printf ... > .bml/env` 로 한 줄을 넣으면 나머지가 함께
사라진다. 실제로 그렇게 `WORKBENCH_HOST` 가 날아가서, 서버는 멀쩡히 떠 있는데
노트북 두 대가 `curl (7)` 로 튕겼다 — 그리고 서버 쪽 화면에는 아무 말도 안
나왔다. `bml data` · `bml host` · `bml password` 는 각각 자기 줄만 고친다.

`bml` 자체의 사용법은 [[bml-command]] 에 있다. `bml status` 가 데이터 위치와
원본 개수를 보여 준다. 여기가 외장 드라이브를
가리키고 있는지 항상 먼저 확인한다.

> 드라이브가 안 잡힌 채로는 `bml` 이 **시작을 거부한다.** 그냥 뒀다면 그 자리에
> 빈 `data/` 가 새로 생기고, 화면에는 셀이 하나도 없는 멀쩡한 워크벤치가 뜬다 —
> 데이터가 날아간 것처럼 보이고, 그 상태로 올린 파일은 나중에 드라이브를 꽂으면
> 보이지 않는 곳에 남는다.

### 외장 드라이브가 WSL 에 안 보일 때

WSL2 는 **VM 이 뜰 때 붙어 있던 드라이브만** `/mnt/<문자>` 로 자동 마운트한다.
외장 SSD 를 나중에 꽂으면 Windows 탐색기에는 D: 가 보이는데 WSL 에는 `/mnt/d`
가 없다. 그때는:

```bash
sudo mkdir -p /mnt/d && sudo mount -t drvfs D: /mnt/d
echo 'D: /mnt/d drvfs defaults,nofail 0 0' | sudo tee -a /etc/fstab   # 재부팅 후에도
```

**`mkdir -p /mnt/d/bml-data` 는 하지 않는다.** `/mnt/d` 가 마운트가 아니면 그
명령은 드라이브가 아니라 리눅스 루트에 같은 이름의 빈 폴더를 만든다. 그 뒤로는
검사가 통과하고, 화면은 셀 0개로 멀쩡히 뜨고, 거기 올린 `.wrd` 는 드라이브를
꽂아도 안 보이는 곳에 쌓인다. `ls` 로도 `[ -d ]` 로도 두 경우가 똑같이 보이므로,
`bml` 이 대신 구분해서 (`/proc/mounts`) 맞는 명령만 안내한다.

## 주소 — `bml status` 가 불러 준다

`hostname -I` 를 직접 읽지 않는다. 그것은 있는 것을 다 뱉는데, 그중 다른
기계에서 통하는 것은 대개 하나뿐이고 맨 앞에 오지도 않는다. 실제로 맨 앞이
`169.254.83.107` (= 주소를 못 받았다는 뜻)이라 한참 헤맸다.

중추 서버에서:

```bash
bml status
```

```
공개        네트워크의 다른 기계에서 접속 가능
접속 주소   http://192.168.0.40:5003   (다른 기계에서: bml use 192.168.0.40)
```

이 줄 대신 `공개  이 기계 안에서만 (localhost)` 이 나오면 `bml host open` 후
`bml restart`. 주소를 못 찾았다고 나오면 아래 "NAT 모드일 때" 로 간다.

### 같은 `192.168.0.x` 인데 서로 안 보일 때 — 망이 둘이다

**이 랩에는 `192.168.0.0/24` 를 쓰는 망이 둘 있다.** 번호가 같아서 화면만
보면 같은 망처럼 보이는데, 서로 ARP 가 안 닿는다. 2026-09-13 에 확정했다.

두 기계의 `arp -a` 를 나란히 놓으면 바로 드러난다 — **게이트웨이 `.1` 의 MAC
이 다르다:**

    192.168.0.4  쪽:  192.168.0.1  →  58-86-94-9f-6a-73
    192.168.0.40 쪽:  192.168.0.1  →  b0-38-6c-19-ea-4b

같은 번호를 다른 장비가 쓰고 있다. `.22` 와 `.25` 도 양쪽 목록에 다 있지만
MAC 이 서로 다르다 — **같은 주소를 서로 다른 기계가 쓴다.**

증상은 이렇게 보인다 (양방향 대칭이다):

    ping 192.168.0.40  →  From 192.168.0.4  Destination Host Unreachable
    ping 192.168.0.4   →  192.168.0.40의 응답: 대상 호스트에 연결할 수 없습니다

**이것은 방화벽이 아니다.** 방화벽이면 "요청 시간이 만료되었습니다" 다.
`대상 호스트에 연결할 수 없습니다` 는 보내는 기계가 ARP 자체를 못 받은 것이라,
아래 방화벽 절차를 아무리 해도 안 바뀐다.

**어느 기계가 되는지 미리 아는 법**: 중추 서버에서 `arp -a` 를 치고, 그
목록에 있는 기계는 `bmlin` 이 된다. 목록에 없으면 다른 망이다 — LAN 으로는
답이 없고 [[vps-rollout]] 의 밖 주소를 쓰거나 선을 옮겨야 한다.

(이 랩에서는 밖 주소도 걸린다 — 아래 절을 보라.)

### 학교 망에서 `bmlwork.kr` 이 막힌다 — `newly-registered-domain`

**추측이 아니라 차단 장비가 스스로 밝혔다.** 평문 80 으로 물어보면
`503` 과 함께 차단 페이지가 온다 (443 은 그냥 reset 이라 아무 말이 없다):

```console
$ curl.exe -v -m 8 http://193.123.161.75/api/health -H "Host: test.bmlwork.kr"
< HTTP/1.1 503 Service Unavailable
...
Web Page Blocked
  User:     166.104.123.27
  URL:      test.bmlwork.kr/api/health
  Category: newly-registered-domain
```

`166.104.x.x` 는 한양대 대역이다. 학교 웹 필터가 **최근 등록된 도메인**
이라는 이유로 막는다. 그래서:

- **이름을 바꿔도 안 풀린다.** `bml.bmlwork.kr` 도 같은 등록 도메인이다.
- **`bmlonly` 도 안 된다.** IP 를 손으로 줘도 막힌다 (`bmlonly` 는 DNS
  우회지 이 차단의 우회가 아니다). 예전에 `lhr.life` 로는 되던 것과 갈리는
  지점이 여기다 — 그때 막힌 곳은 DNS 였다.
- **학교 밖에서는 멀쩡하다.** 폰 LTE 로는 열린다.
- 이 판정은 **시간이 지나면 저절로 풀릴 수 있다** — "newly-registered" 는
  도메인이 나이를 먹으면 재분류되는 항목이다. 몇 주 뒤 다시 재 본다.

#### 뚫은 방법 — 이름을 하나 더 단다 (ADR 0037)

**필터는 이름을 보고, 포트는 안 가린다.** 그래서 포트를 옮기는 우회
(8443)는 실패했고 — TCP 는 붙는데 TLS 에서 reset 이다 — **이름을 바꾸는
우회는 통했다.**

같은 VPS 에 `vps-setup.sh` 를 다른 이름으로 한 번 더 돌리면 된다. 새 장치도
새 터널도 없다:

```bash
sudo bash vps-setup.sh 193-123-161-75.sslip.io <메일>
```

`sslip.io` 는 **등록할 것이 없다** — `193-123-161-75.sslip.io` 는 그 숫자가
곧 그 IP 로 풀린다. 가입도, DNS 레코드도, 기다림도 없고, 오래된 도메인이라
"newly-registered" 에 안 걸린다.

끝나면 학교 안 기계에서:

```bash
bmlout https://193-123-161-75.sslip.io
```

| 어디 | 주소 |
|---|---|
| 학교 안 (필터 뒤) | `https://193-123-161-75.sslip.io` |
| 학교 밖 | `https://test.bmlwork.kr` — 위 주소도 된다 |
| 중추 서버와 같은 랜 | `bmlin 192.168.0.40` — 가장 빠르다 |

터널은 **그대로 하나다.** nginx 가 이름 둘을 받아 같은
`127.0.0.1:5003` 으로 넘길 뿐이다. `bml share domain` 도 안 바꾼다.

#### 화이트리스트도 넣어 둔다

위 차단 페이지를 그대로 첨부하면 된다 — `URL` 과 `Category` 가 다 적혀
있다. **`bmlwork.kr` 및 하위 도메인 전체**로 요청한다. 풀리면 두 이름을
하나로 합칠 수 있다. 기준이 90일인 벤더도 있으니 저절로 풀리기만
기다리지는 않는다.

### 열리긴 하는데 느릴 때 — `bml speed`

**느린 그 기계에서** 친다:

```bash
bml speed
```

망(연결·받는 속도)과 서버(대시보드 계산)를 따로 재서 어느 쪽인지 말한다. 둘 다 빠르다고 나오면 남는 것은
그 PC 의 브라우저다. `서버 계산이 느립니다` 가 나오면 중추 서버 PC 에서도 쳐서 두 화면을 견준다 — 숫자가
같으면 동료 PC 와는 상관이 없다.

### 그래도 안 열리면 — 방화벽

Windows 가 들어오는 5003 을 막는다. 그 PC 에서 **관리자** PowerShell
(Win+X → *터미널(관리자)*) 로 한 번:

```powershell
New-NetFirewallRule -DisplayName "BML 5003" -Direction Inbound -LocalPort 5003 `
  -Protocol TCP -Action Allow
```

`액세스가 거부되었습니다` 가 나오면 관리자 창이 아니다.

### 주소를 못 찾을 때 — WSL 이 NAT 뒤에 있다

`bml status` 가 `접속 주소 찾지 못했습니다` 로 끝나면 그 WSL 은 **NAT** 모드다.
WSL2 의 네트워크 방식은 둘이고, **mirrored** 면 WSL 이 Windows 의 주소를 그대로
쓰므로 위의 것으로 끝이다. **NAT**(기본값) 면 WSL 이 `172.x` 사설망 안에 있어서
Windows 로 들어온 포트를 WSL 로 넘겨 주어야 한다. 길이 둘이다.

`bml status` 도 같은 두 길을 찍는다 — 화면에는 이 기계의 실제 `172.x` 까지 채워
나오므로, 그 앞에 앉아 있다면 화면 쪽이 낫다.

**A. mirrored 로 바꾼다 (권장).** 포워딩이 필요 없어지고, WSL 을 재시작해도
풀리지 않는다. **WSL 터미널에서 한 줄이면 된다** — 창을 옮길 것 없다:

```bash
bml mirrored
```

Windows 쪽 `%USERPROFILE%\.wslconfig` 를 찾아 고치고 (고치기 전 파일은
`.wslconfig.bml-bak` 로 남긴다), 그다음 할 일까지 이어서 찍는다. 상호운용이
꺼져 있어 그 폴더를 찾지 못하면 **아무것도 쓰지 않고** 아래 PowerShell 한 줄을
대신 준다 — 짐작해서 남의 폴더에 쓰지 않는다.

PowerShell 쪽에서 직접 하려면 (관리자 아니어도 된다) 이 **한 줄**:

```powershell
$f="$env:USERPROFILE\.wslconfig"; $e=New-Object System.Text.UTF8Encoding($false); $t=''; if(Test-Path -LiteralPath $f){if((Get-Item -LiteralPath $f -Force).LinkType){throw "$f 는 링크입니다 - 무엇을 고치게 될지 알 수 없어 멈춥니다"}; $t=[IO.File]::ReadAllText($f,$e)}; if($t -notmatch '(?m)^[ \t]*networkingMode[ \t]*=[ \t]*mirrored[ \t]*\r?$'){if((Test-Path -LiteralPath $f) -and -not (Test-Path -LiteralPath "$f.bml-bak")){Copy-Item -LiteralPath $f -Destination "$f.bml-bak" -ErrorAction Stop}; if($t -match '(?m)^[ \t]*networkingMode'){$t=$t -replace '(?m)^[ \t]*networkingMode[ \t]*=[^\r\n]*','networkingMode=mirrored'}elseif($t -match '(?m)^\[wsl2\]'){$t=$t -replace '(?m)^\[wsl2\]',"[wsl2]`r`nnetworkingMode=mirrored"}else{$t="[wsl2]`r`nnetworkingMode=mirrored`r`n$t"}; [IO.File]::WriteAllText($f,$t,$e)}; Get-Content -LiteralPath $f
```

이 한 줄이 지키는 것: 인코딩을 **명시한 UTF-8(BOM 없음)** 로 읽고 쓴다 —
`Get-Content`/`Set-Content` 의 기본값은 Windows PowerShell 5.1 에서 ANSI 라,
한글이 든 `.wslconfig` 를 CP949 로 다시 써 버린다. 링크면 멈추고, 이미
mirrored 면 아무것도 안 하며, 백업(`.bml-bak`)은 없을 때만 만들고 있으면 덮지
않는다. PowerShell 7.4.6 으로 다섯 경우 + 한글 UTF-8 + 링크 + 기존 백업까지
돌려 확인했다.

어느 쪽이든 그다음 `wsl --shutdown` (WSL 안에서라면 `wsl.exe --shutdown`),
그리고 WSL 터미널을 다시 연다.

이 한 줄이 하는 일은 `%USERPROFILE%\.wslconfig` 를 이렇게 만드는 것뿐이다:

```ini
[wsl2]
networkingMode=mirrored
```

**이 두 줄은 파일 내용이지 명령이 아니다.** 예전에는 `bml status` 가 이 두 줄만
찍었고, 실제로 PowerShell 에 그대로 붙여넣어 `'networkingMode=mirrored' 용어가
... 인식되지 않습니다` 를 본 일이 있다. 오류 문구에 '파일' 이라는 말이 없어서
원인을 알 수 없다. 그래서 파일을 고치는 일까지 명령 한 줄로 준다 — 위의 것을
쓰면 손으로 파일을 만들 일이 없다. 이미 있는 `.wslconfig` 는 덮어쓰지 않고,
`[wsl2]` 절이 있으면 그 안에 넣고, `networkingMode=NAT` 라고 적혀 있으면 그 줄만
바꾼다. 두 번 눌러도 결과가 같다.

**Windows 11 22H2 미만이면 mirrored 는 오류 없이 무시된다.** `wsl --shutdown`
후에도 `bml status` 가 여전히 주소를 못 찾으면 그 경우이니 B 로 간다.

**B. NAT 그대로 두고 포워딩한다.** WSL 을 재시작할 때마다 다시 해야 한다.
관리자 PowerShell:

```powershell
wsl hostname -I        # 172. 로 시작하는 것을 고른다 (실제 값으로 바꿔 넣는다)

netsh interface portproxy add v4tov4 listenport=5003 listenaddress=0.0.0.0 `
  connectport=5003 connectaddress=172.28.144.1
```

`connectaddress=` 뒤에 `<...>` 같은 자리표시자를 그대로 두면 `구문이 올바르지
않습니다` 가 난다 — `bml status` 는 이 줄을 실제 `172.x` 까지 채워서 준다.
WSL 을 재시작하면 `172.x` 가 바뀌므로 다시 해야 한다
(`netsh interface portproxy reset` 후 add).

mirrored 모드에서는 이 portproxy 를 **넣지 않는다** — 넣으면 오히려 꼬인다.
어느 쪽인지는 `%USERPROFILE%\.wslconfig` 의 `networkingMode` 로 정해진다.

## 다른 사람들 (설치할 것 없음)

브라우저에서 `http://<그 IPv4>:5003`. 업로드도, 질량 입력도, 그룹·프리셋도 전부
그 서버에 바로 들어간다 — 저장한 순간 **모두의 것**이다.

## 이미 `bml` 이 깔린 기계 — `bml use`

노트북에도 저장소를 받아 뒀다면, 거기서 그냥 `bml` 을 치면 **그 노트북에**
서버가 뜬다. 데이터는 git 을 타고 오지 않으므로 셀이 0개인 멀쩡한 화면이 뜨고,
주소까지 똑같은 `localhost:5003` 이라 어느 쪽을 보고 있는지 화면으로는 알 수
없다. 한 번 정해 두면 그 뒤로 `bml` 이 중추 서버를 연다:

```bash
bml use 192.168.0.7     # 중추 서버 PC 의 LAN 주소 (포트 생략하면 5003)
bml stop                # 이 기계에 떠 있던 서버는 내린다
bml                     # 이제 중추 서버가 열린다
```

| | |
|---|---|
| `bml use` | 지금 설정을 보여 준다 |
| `bml use <주소>` | 그 주소를 쓴다 — 닿는 것을 확인한 뒤 `.bml/env` 에 적는다 |
| `bml use off` | 해제. 이 기계가 다시 자기 서버를 띄운다 |

**닿는지 본 뒤에만 저장한다.** 못 닿는 주소가 적혀 있으면 그 뒤로 `bml` 이
매번 실패하는데, 사람은 방금 적은 주소가 아니라 서버 쪽을 의심한다.

`bml dev` 는 이 설정과 무관하게 자기 서버를 띄운다 — 코드를 고칠 때 쓰는
것이라 그렇고, 그때 보이는 데이터가 다르다는 것은 실행할 때 알려 준다.

**화면은 스스로 갱신된다.** 누가 무엇을 바꾸면 열려 있는 모든 화면이 그 자리에서
따라온다 (서버가 변경 알림을 흘려보내고, 각 화면이 자기가 보여 주는 것만 다시
읽는다). 구동 중인 셀의 새 사이클처럼 아무도 "편집" 하지 않는 변화는 알림이
오지 않으므로, 대시보드는 30초마다 한 번 더 읽는다.

타이핑 중에는 갱신이 그 칸을 건드리지 않는다. 질량이나 조성을 고치는 도중에 남의
편집이 들어와도 입력하던 값은 그대로 남는다 — 반쯤 친 질량이 소리 없이 사라지면
저장한 줄 알고 넘어가게 되고, 그 셀의 모든 mAh/g 가 옛 질량으로 남는다.

WSL 자체 설치는 [[wsl-setup]] 에 있다. 띄웠는데 다른 기계에서 안 보이면 위의
"주소" 절로 돌아간다 — 거의 항상 포트 포워딩이나 방화벽이다.

## 이름 — 누가 무엇을 했는지

처음 접속하면 이름을 한 번 묻는다. 그 뒤로 올린 파일과 고친 값에 그 이름이
붙는다:

- 셀 화면 제목 아래 — `마지막 수정 · 안용훈 · 3시간 전`
- 파일 카드 — `올림 · 안용훈 · 어제`
- 프리셋 목록 — 누가 저장했는지
- 대시보드 아래 **최근 활동** — 누가 무엇을 바꿨는지 12줄

이름은 상단 막대에서 언제든 바꾼다. 브라우저마다 따로 저장되므로 실험실 공용
PC 와 자기 노트북에 각각 적어 두면 된다.

> **로그인이 아니다.** 아무도 검증하지 않으므로 누구든 아무 이름이나 댈 수
> 있다 (ADR 0012). 이 랩에서 실제로 하는 질문은 "이 질량 누가 바꿨어" 이지
> "네가 너임을 증명해라" 가 아니라서 그렇게 뒀다. 이름을 안 적어도 전부
> 동작하고, 기록에 "이름 없음" 으로 남는다.

## 원본 `.wrd` 다시 받기

셀 화면의 파일 카드에서 **원본 .wrd**. 올린 바이트가 그대로 내려온다 — 파일
이름이 곧 sha256 이라 올라간 것과 같음이 증명된다. 어느 기계에서 접속하든
받을 수 있으므로, 원본을 워크벤치에 맡기는 것이 편도 여행이 아니다.

## 백업 — push 를 대신하는 것

중추 서버의 디스크 한 장에 전부 들어 있으므로, 그 한 장이 죽으면 전부 사라진다.

```bash
bml backup /mnt/f/bml-backup      # .bml/env 에 WORKBENCH_BACKUP 이 있으면 인자 생략
```

복사하는 것과 안 하는 것:

| | 복사 | 왜 |
|---|---|---|
| `uploads/*.wrd` | O | 다시 만들 수 없다. 잃으면 측정을 잃는다 |
| `workbench.db` | O | 질량·조성·그룹·프리셋. 작고, 사람의 시간이다 |
| `runs/` (파싱 캐시) | X | 원본에서 다시 만들어진다 (ADR 0003). 용량의 대부분 |

두 번째 백업부터는 싸다 — 파일 이름이 곧 내용 해시라, 이미 있는 것은 건드리지
않는다. 데이터베이스는 SQLite 자체의 backup API 로 복사하므로 **서버가 돌고
있어도 안전하다** (`cp` 로 복사한 라이브 DB 는 오류 없이 열리고 행이 비는 수가
있다 — 백업으로서는 최악의 실패다).

주기적으로 돌리려면 (매일 새벽 3시):

```bash
crontab -e
0 3 * * * cd ~/Yonghoon-DEM-DFT && ./tools/bml backup /mnt/f/bml-backup >> /tmp/bml-backup.log 2>&1
```

## 다른 공유기에 있을 때 — `bml share`

실험실 PC 가 `192.168.0.x`, 집 노트북이 `192.168.1.x` 면 서로 못 닿는다.
사설 주소끼리는 원래 그렇고, 방화벽을 아무리 열어도 달라지지 않는다.

`bml share` 가 임시 터널을 하나 열어 준다. **켜는 동안만** 열린다 (ADR 0014).

```bash
bml password <암호>     # 한 번만.  6자 이상
bml restart             # 떠 있는 서버에 반영
bml share               # 주소가 나온다
bml share stop          # 닫는다
```

```
✓ 열렸습니다 → https://odd-lamp-9k2.trycloudflare.com

  다른 기계에서  bml use https://odd-lamp-9k2.trycloudflare.com
```

상대는 그 주소를 브라우저로 열어도 되고, `bml use <주소>` 로 등록해도 된다.
처음 한 번 암호를 묻고, 그 뒤로는 평소와 똑같다.

터널은 **창과 무관하게** 돈다. 창을 닫아도, 로그아웃해도 열려 있고, `bml share
stop` 이나 `bml stop` 이 닫는다. 지금 무엇이 열려 있는지는 `bml status` 의
`공유 주소` 줄에 있다.

주소는 **열 때마다 바뀐다.** 껐다 켜면 다시 알려 줘야 한다 — 잊고 열어 두는
것보다 낫다고 보고 그렇게 뒀다.

> 받은 주소에서 **Cloudflare 오류 1033** (HTTP 530) 이 나오면 터널이 Cloudflare
> 에 안 붙은 것이다. 주소가 틀린 것도, 암호 문제도 아니다. `bml share` 를 다시
> 하면 대개 붙는다.

### 터널이 아예 안 열릴 때

둘 다 실패하면 로그 마지막 줄을 그 자리에 찍는다. 어느 포트가 열려 있는지
직접 보려면:

```bash
for hp in "region1.v2.argotunnel.com 7844" "localhost.run 22"; do
  set -- $hp
  timeout 6 bash -c "exec 3<>/dev/tcp/$1/$2" 2>/dev/null \
    && echo "$1:$2  열림" || echo "$1:$2  막힘"
done
```

둘 다 막혀 있으면 이 망에서 밖으로 나가는 터널은 안 된다. 휴대폰 테더링으로
잠깐 바꾸거나, 같은 공유기 안이라면 터널 없이 `bml status` 의 `접속 주소` 를
쓴다.

터널은 두 가지 중에서 **망을 보고** 고른다 (ADR 0014).

| | 붙는 곳 | 필요한 것 |
|---|---|---|
| Cloudflare | 7844/TCP | `cloudflared` — `bml share` 가 `.bml/bin/` 에 받아 둔다 |
| localhost.run | 22/TCP (SSH) | 없음 |

`bml share` 가 7844 를 먼저 찔러 본다. 열려 있으면 Cloudflare, 막혀 있으면 SSH.
학교·회사 망에서는 7844 가 막혀 있는 일이 흔하다 — 이 랩이 그렇다.
한쪽만 시키려면 `WORKBENCH_TUNNEL=ssh bml share` (또는 `=cloudflare`).

어느 쪽이든 계정도 도메인도 공유기 설정도 필요 없다.

> **암호 없이는 열리지 않는다.** 이 앱에는 로그인이 없어서, 주소를 아는 사람은
> 전부 읽고 전부 지울 수 있다. `bml share` 는 `.bml/env` 에 암호가 있는지,
> 그리고 **떠 있는 서버가 실제로 그것을 들고 있는지**(`/api/samples` 가 401 인지)
> 확인하고서야 연다. 적어 두고 `bml restart` 를 안 하면 문 없는 워크벤치가
> 인터넷에 뜨기 때문이다.

**하지 말 것**: 공유기에서 5003 포트를 인터넷으로 여는 것 (+DDNS). 그것은 끄는
것을 잊는 방식이고, 잊는 순간이 곧 상시 공개다.

## 자주 겪는 것

**라이브러리가 비어 보인다** → `bml status` 로 데이터 위치를 확인한다.
드라이브가 빠졌거나 `.bml/env` 가 없는 기계에서 띄운 것이다.

**"원본 파일이 storage 에 없습니다"** → 드라이브가 마운트되지 않았다.
`.wrd` 는 절대 지우지 않으므로(CLAUDE.md §0.2), 대개 케이블 문제다.

**노트북에서 `bml` 을 쳤더니 셀이 0개다** → 그 노트북에 자기 서버가 뜬 것이다.
`bml status` 의 `데이터` 줄이 그 노트북 안을 가리키고 원본이 0개면 그 경우다.
`bml use <중추 서버 주소>` 로 한 번 정해 두면 그 뒤로는 중추 서버가 열린다.

**노트북에서도 띄우고 싶다** → 띄울 수는 있지만 그 순간 데이터가 두 벌이 된다.
보기만 할 것이면 브라우저로 중추 서버를 여는 쪽이 항상 낫다. 코드를 고칠 때만
`bml dev` 를 자기 기계에서 쓴다.

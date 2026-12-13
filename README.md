# IncidentDesk × ForensicDesk
### 보안 사고 관리 및 디지털 포렌식 분석 시스템

## 1. 프로젝트 소개

IncidentDesk와 ForensicDesk는 Keycloak 기반 SSO(Single Sign-On)를 적용한 보안 사고 관리 및 디지털 포렌식 분석 시스템입니다.

두 개의 독립적인 웹 서비스가 하나의 인증 서버를 공유하여 사용자에게 통합 로그인 기능을 제공합니다.

IncidentDesk에서는 보안 사고를 등록하고 증거 파일을 관리하며, ForensicDesk에서는 증거 파일의 무결성을 검사하고 디지털 포렌식 분석 보고서를 작성합니다.

또한 SHA-256 해시 알고리즘과 ECDSA 전자서명 기술을 적용하여 증거 파일 및 분석 보고서의 무결성을 확인하고 전자서명을 검증할 수 있도록 구현하였습니다.

## 2. 프로젝트 목표

- Keycloak을 이용한 SSO 인증 시스템 구현
- 두 웹 서비스 간 통합 로그인 및 로그아웃 구현
- SHA-256 기반 증거 파일 무결성 검사
- ECDSA 기반 분석 보고서 전자서명 생성
- 공개키를 이용한 전자서명 검증
- 데이터 변조 여부를 확인하는 테스트 구현

## 3. 주요 기능

### 3.1 인증 및 SSO

- Keycloak 기반 OpenID Connect 인증
- IncidentDesk와 ForensicDesk 간 SSO
- 한쪽 서비스에서 로그아웃하면 양쪽 서비스의 로그인 세션 종료
- 새로운 브라우저 세션에서 재인증 확인

### 3.2 IncidentDesk

- 보안 사고 등록 및 관리
- 사고 제목, 상세 내용, 심각도 입력
- 증거 파일 첨부 및 저장
- 증거 파일의 SHA-256 해시 생성
- 분석 보고서 조회
- ECDSA 전자서명 검증

### 3.3 ForensicDesk

- 등록된 보안 사고 목록 조회
- 증거 파일 SHA-256 무결성 검사
- 디지털 포렌식 분석 보고서 작성
- 분석 보고서 SHA-256 해시 생성
- ECDSA 개인키를 이용한 전자서명 생성

### 3.4 암호화 기술

**SHA-256**
- 증거 파일의 해시값 생성
- 분석 보고서의 해시값 생성
- 원본 해시값과 현재 해시값 비교
- 파일 및 보고서 변조 여부 확인

**ECDSA**
- 개인키를 이용한 분석 보고서 전자서명 생성
- 공개키를 이용한 전자서명 검증
- 보고서 내용이 변경된 경우 기존 전자서명 검증 실패 확인

**키 관리 구조**
- ForensicDesk: 개인키 보유 및 전자서명 생성
- IncidentDesk: 공개키 보유 및 전자서명 검증
- 개인키는 GitHub에 업로드하지 않으며 공개키만 공유

## 4. 개발 환경 및 기술 스택

| 구분 | 사용 기술 |
|---|---|
| 프로그래밍 언어 | Python |
| 웹 프레임워크 | Flask |
| 인증 시스템 | Keycloak |
| 인증 프로토콜 | OpenID Connect |
| 인증 라이브러리 | Authlib |
| 데이터베이스 | SQLite |
| 해시 알고리즘 | SHA-256 |
| 전자서명 | ECDSA (SECP256R1) |
| 암호화 라이브러리 | cryptography |
| 프론트엔드 | HTML, CSS |
| 실행 환경 | Docker, Docker Compose |

## 5. 프로젝트 구조

```text
incidentdesk-forensicdesk/
│
├── incidentdesk/
│   ├── templates/
│   │   └── incidents.html
│   ├── __init__.py
│   ├── app.py
│   ├── crypto_verify.py
│   └── public_key.pem
│
├── forensicdesk/
│   ├── templates/
│   │   ├── cases.html
│   │   └── report.html
│   ├── __init__.py
│   ├── app.py
│   └── crypto_sign.py
│
├── shared/
│   ├── __init__.py
│   ├── auth.py
│   ├── database.py
│   └── crypto_utils.py
│
├── keys/
│   └── private_key.pem
│
├── uploads/
│   └── evidence/
│
├── docker-compose.yml
├── requirements.txt
├── .env
├── .env.example
├── .gitignore
├── README.md
├── tamper_test.py
└── evidence_tamper_test.py
```

※ `keys/`, `.env`, `uploads/`, 데이터베이스 파일은 로컬에서 생성 및 관리하며 GitHub에서는 제외합니다.

※ `keys/private_key.pem`은 ForensicDesk에서 사용하며, `incidentdesk/public_key.pem`은 전자서명 검증에 사용합니다.

## 6. 설치 및 실행 방법

### 6.1 사전 준비

다음 프로그램이 필요합니다.

- Python
- Docker Desktop
- Git

### 6.2 GitHub 저장소 다운로드

```bash
git clone https://github.com/12100u/incidentdesk-forensicdesk.git

cd incidentdesk-forensicdesk
```

※ 현재 저장소는 Private이므로 저장소 접근 권한이 필요합니다.

### 6.3 Python 가상환경 생성

Windows CMD 기준:

```cmd
python -m venv .venv

.venv\Scripts\activate.bat
```

### 6.4 라이브러리 설치

```bash
python -m pip install -r requirements.txt
```

### 6.5 환경변수 설정

프로젝트 최상위 폴더에 있는 `.env.example` 파일을 복사하여 `.env` 파일을 생성합니다.

PowerShell 기준:

```powershell
Copy-Item .env.example .env
```

생성된 `.env` 파일을 열고 실제 환경에 맞는 값을 입력합니다.

```dotenv
KEYCLOAK_SERVER=http://localhost:8080
KEYCLOAK_REALM=incident-forensic

INCIDENT_CLIENT_ID=incidentdesk
INCIDENT_CLIENT_SECRET=발급받은_IncidentDesk_Client_Secret

FORENSIC_CLIENT_ID=forensicdesk
FORENSIC_CLIENT_SECRET=발급받은_ForensicDesk_Client_Secret

FLASK_SECRET_KEY=직접_생성한_긴_비밀키

KEYCLOAK_ADMIN_USERNAME=admin
KEYCLOAK_ADMIN_PASSWORD=직접_설정한_관리자_비밀번호
```

실제 Client Secret과 비밀번호를 입력해야 합니다.

**주의:** 실제 비밀번호와 Secret이 들어 있는 `.env` 파일은 GitHub에 업로드하지 않습니다.

### 6.6 Keycloak 실행

Docker Desktop을 실행한 상태에서 프로젝트 최상위 폴더의 터미널에 다음 명령어를 입력합니다.

```bash
docker compose up -d
```

Keycloak 관리자 페이지:

http://localhost:8080/admin/

관리자 계정 정보는 `.env`에 설정한 값을 사용합니다.

### 6.7 Keycloak 초기 설정

Keycloak 관리자 페이지에서 다음 설정을 진행합니다.

**Realm 생성**

- Realm 이름: `incident-forensic`

**Client 등록**

첫 번째 Client:
- Client ID: `incidentdesk`
- Client Type: OpenID Connect
- Client Authentication: ON
- Standard Flow: ON
- Valid Redirect URIs: `http://localhost:5000/*`
- Valid Post Logout Redirect URIs: `http://localhost:5000/*`
- Web Origins: `http://localhost:5000`

두 번째 Client:
- Client ID: `forensicdesk`
- Client Type: OpenID Connect
- Client Authentication: ON
- Standard Flow: ON
- Valid Redirect URIs: `http://localhost:5001/*`
- Valid Post Logout Redirect URIs: `http://localhost:5001/*`
- Web Origins: `http://localhost:5001`

각 Client의 Secret을 확인한 후 `.env`에 입력합니다.

**테스트 사용자 생성**

Keycloak의 Users 메뉴에서 테스트용 사용자를 생성하고 비밀번호를 설정합니다.

### 6.8 IncidentDesk 실행

첫 번째 터미널에서 다음 명령어를 실행합니다.

```bash
python -m incidentdesk.app
```

접속 주소:

http://localhost:5000

사고 관리 페이지:

http://localhost:5000/incidents

### 6.9 ForensicDesk 실행

두 번째 터미널에서 다음 명령어를 실행합니다.

```bash
python -m forensicdesk.app
```

접속 주소:

http://localhost:5001

포렌식 분석 페이지:

http://localhost:5001/cases

※ 두 웹 서비스는 각각 별도의 터미널에서 실행해야 합니다.

※ SSO 테스트에서는 `localhost` 주소를 일관되게 사용합니다.

## 7. 데이터 처리 과정

### 7.1 보안 사고 등록

1. IncidentDesk에서 사고 정보를 입력합니다.
2. 증거 파일을 첨부합니다.
3. 증거 파일을 로컬 저장소에 저장합니다.
4. SHA-256 해시값을 계산합니다.
5. 사고 정보와 해시값을 SQLite 데이터베이스에 저장합니다.

### 7.2 증거 파일 무결성 검사

1. ForensicDesk에서 등록된 사고를 조회합니다.
2. 저장된 증거 파일을 불러옵니다.
3. SHA-256 해시값을 다시 계산합니다.
4. 기존에 저장된 해시값과 비교합니다.
5. 일치 여부에 따라 무결성 검사 결과를 표시합니다.

### 7.3 분석 보고서 전자서명

1. ForensicDesk에서 분석 보고서를 작성합니다.
2. 보고서의 SHA-256 해시값을 계산합니다.
3. 개인키를 이용하여 ECDSA 전자서명을 생성합니다.
4. 보고서, 해시값, 전자서명을 데이터베이스에 저장합니다.
5. 공개키를 IncidentDesk에 제공하여 검증에 사용합니다.

### 7.4 전자서명 검증

1. IncidentDesk에서 저장된 분석 보고서를 조회합니다.
2. 보고서의 SHA-256 해시값을 다시 계산합니다.
3. 기존 해시값과 비교합니다.
4. 공개키를 이용하여 ECDSA 전자서명을 검증합니다.
5. 해시와 전자서명이 모두 유효하면 검증 성공으로 표시합니다.

## 8. 테스트 항목 및 결과

| 테스트 항목 | 확인 내용 | 결과 |
|---|---|---|
| SSO 로그인 | IncidentDesk 인증 후 ForensicDesk 자동 로그인 | 성공 |
| 통합 로그아웃 | 한쪽에서 로그아웃 시 양쪽 세션 종료 | 성공 |
| 신규 브라우저 세션 | 새로운 세션에서 재인증 확인 | 성공 |
| 사고 등록 | 사고 정보 데이터베이스 저장 | 성공 |
| 증거 파일 업로드 | 증거 파일 저장 | 성공 |
| 증거 무결성 검사 | SHA-256 해시 비교 | 성공 |
| 증거 파일 변조 테스트 | 변경된 파일의 해시 불일치 확인 | 성공 |
| 보고서 작성 | 분석 보고서 저장 | 성공 |
| ECDSA 전자서명 생성 | 개인키를 이용한 서명 생성 | 성공 |
| ECDSA 전자서명 검증 | 공개키를 이용한 서명 검증 | 성공 |
| 보고서 변조 테스트 | 변경된 보고서의 해시 및 서명 검증 실패 | 성공 |
| 키 분리 | 개인키와 공개키 사용 영역 분리 | 성공 |

## 9. 변조 테스트 실행 방법

프로젝트 최상위 폴더에서 실행합니다.

**분석 보고서 변조 테스트**

```bash
python tamper_test.py
```

예상 결과:

```text
SHA-256 일치 여부: False
ECDSA 서명 검증 결과: False

테스트 성공! 보고서 변조를 감지했습니다.
```

**증거 파일 변조 테스트**

```bash
python evidence_tamper_test.py
```

예상 결과:

```text
SHA-256 일치 여부: False

테스트 성공! 증거 파일 변조를 감지했습니다.
```

두 테스트는 메모리에서 변조 상황을 가정하므로 실제 데이터베이스와 원본 증거 파일은 변경하지 않습니다.

## 10. 보안 관련 참고 사항

- `.env` 파일에는 Client Secret 및 비밀번호가 포함되므로 GitHub에 업로드하지 않습니다.
- ECDSA 개인키는 외부에 공개하지 않습니다.
- 공개키는 전자서명 검증을 위해 별도로 배포합니다.
- SHA-256 해시는 파일 또는 보고서 내용의 변경 여부를 확인하는 데 사용합니다.
- ECDSA 전자서명은 서명에 사용된 개인키와 대응하는 공개키로 서명 및 내용의 유효성을 확인합니다.
- 전자서명만으로 보고서 내용의 사실 여부까지 증명할 수는 없습니다.
- 공개키가 실제 서명자와 연결된 신뢰할 수 있는 키인지 별도로 확인해야 합니다.

본 프로젝트는 학습 및 시연을 목적으로 구현한 로컬 개발용 시스템이며, 실제 운영 환경에 적용하기 위해서는 키 관리, 접근 제어, HTTPS, 데이터베이스 보호 등의 추가적인 보안 조치가 필요합니다.

## 11. 프로젝트 목적 및 기대 효과

본 프로젝트는 두 개의 웹 서비스에 SSO 인증을 적용하고, SHA-256과 ECDSA를 활용하여 증거 파일 및 분석 보고서의 무결성을 확인하는 시스템을 구현하는 것을 목적으로 합니다.

Keycloak을 통한 인증 통합과 암호화 기술을 직접 구현하고 테스트함으로써 인증 시스템과 디지털 포렌식 과정에서 활용되는 보안 기술에 대한 이해를 높이고자 합니다.

## 12. GitHub Repository

https://github.com/12100u/incidentdesk-forensicdesk

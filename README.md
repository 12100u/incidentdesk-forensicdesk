# IncidentDesk × ForensicDesk
### 보안 사고 관리 및 디지털 포렌식 분석 시스템

## 1. 프로젝트 소개

IncidentDesk와 ForensicDesk는 Keycloak 기반 SSO를 적용한 보안 사고 관리 및 디지털 포렌식 분석 시스템입니다.

두 개의 독립적인 웹 서비스가 하나의 인증 서버를 공유하여 사용자에게 통합 로그인 기능을 제공합니다.

IncidentDesk에서는 보안 사고를 등록하고 증거 파일을 관리하며, ForensicDesk에서는 증거 파일의 무결성을 확인하고 분석 보고서를 작성합니다.

분석 보고서는 ECDSA 전자서명을 통해 서명하고, 공개키를 이용하여 전자서명의 유효성을 검증합니다.

## 2. 주요 기능

### 인증 및 접근 관리
- Keycloak 기반 OpenID Connect 인증
- IncidentDesk와 ForensicDesk 간 SSO
- 양방향 통합 로그아웃

### IncidentDesk
- 보안 사고 등록 및 관리
- 증거 파일 첨부 및 저장
- 증거 파일 SHA-256 해시 생성
- 분석 보고서 조회
- ECDSA 전자서명 검증

### ForensicDesk
- 등록된 보안 사고 조회
- 증거 파일 SHA-256 무결성 검사
- 디지털 포렌식 분석 보고서 작성
- ECDSA 전자서명 생성
- 분석 보고서의 SHA-256 해시 저장

### 암호화 기술
- **SHA-256:** 증거 파일 및 분석 보고서의 해시값 생성과 무결성 확인
- **ECDSA:** 분석 보고서의 전자서명 생성 및 검증

## 3. 개발 환경 및 기술 스택

| 구분 | 사용 기술 |
|---|---|
| 프로그래밍 언어 | Python |
| 웹 프레임워크 | Flask |
| 인증 및 SSO | Keycloak, OpenID Connect, Authlib |
| 데이터베이스 | SQLite |
| 해시 알고리즘 | SHA-256 |
| 전자서명 | ECDSA (SECP256R1) |
| 암호화 라이브러리 | cryptography |
| 프론트엔드 | HTML, CSS |
| 실행 환경 | Docker |

## 4. 프로젝트 구조

```text
incidentdesk-forensicdesk/
│
├── incidentdesk/
│   ├── templates/
│   │   └── incidents.html
│   ├── __init__.py
│   └── app.py
│
├── forensicdesk/
│   ├── templates/
│   │   ├── cases.html
│   │   └── report.html
│   ├── __init__.py
│   └── app.py
│
├── shared/
│   ├── __init__.py
│   ├── auth.py
│   ├── database.py
│   └── crypto_utils.py
│
├── docker-compose.yml
├── requirements.txt
├── README.md
└── .gitignore
```

※ `.env`, `keys/`, `uploads/`, 데이터베이스 파일 등은 보안을 위해 GitHub에서 제외합니다.

## 5. 실행 방법

### 1) 사전 준비
- Python 설치
- Docker Desktop 설치 및 실행
- Git 설치

### 2) 프로젝트 다운로드

```bash
git clone https://github.com/12100u/incidentdesk-forensicdesk.git
cd incidentdesk-forensicdesk
```

### 3) 가상환경 생성 및 활성화

Windows CMD 기준:

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

### 4) 라이브러리 설치

```bash
python -m pip install -r requirements.txt
```

### 5) 환경변수 설정

프로젝트 최상위 폴더에 `.env` 파일을 생성하고 다음 항목을 설정합니다.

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

위 값은 설정 예시이며 실제 Client Secret과 비밀번호를 입력해야 합니다.

### 6) Keycloak 실행

```bash
docker compose up -d
```

Keycloak 관리자 페이지:

```text
http://localhost:8080/admin/
```

Realm을 `incident-forensic`으로 생성하고 다음 두 Client를 등록합니다.

- incidentdesk
- forensicdesk

두 Client 모두 OpenID Connect를 사용하고 Standard Flow를 활성화합니다.

Redirect URI는 각각 다음과 같이 설정합니다.

```text
http://localhost:5000/*
http://localhost:5001/*
```

각 Client의 Secret을 확인하여 `.env`에 입력합니다.

### 7) IncidentDesk 실행

첫 번째 터미널에서:

```bash
python -m incidentdesk.app
```

접속 주소:

http://localhost:5000

### 8) ForensicDesk 실행

두 번째 터미널에서:

```bash
python -m forensicdesk.app
```

접속 주소:

http://localhost:5001

두 웹사이트는 각각 별도의 터미널에서 실행해야 합니다.

## 6. 주요 테스트 항목

| 테스트 항목 | 확인 내용 |
|---|---|
| SSO 로그인 | 한 서비스에 로그인한 후 다른 서비스에 추가 인증 없이 접근 |
| 통합 로그아웃 | 한 서비스에서 로그아웃하면 양쪽 서비스의 세션 종료 |
| 사고 등록 | 사고 정보 및 증거 파일 저장 |
| 증거 무결성 검사 | SHA-256 해시값 비교 |
| 보고서 전자서명 | ECDSA 개인키를 이용한 서명 생성 |
| 전자서명 검증 | 공개키를 이용한 서명 검증 |
| 보고서 변조 테스트 | 변경된 보고서의 해시 및 서명 검증 실패 |
| 증거 파일 변조 테스트 | 변경된 증거 파일의 해시 불일치 확인 |

## 7. 보안 관련 참고 사항

- `.env` 파일에는 인증 정보와 비밀키가 포함되므로 GitHub에 업로드하지 않습니다.
- ECDSA 개인키는 외부에 공개하지 않습니다.
- 증거 파일과 데이터베이스는 로컬 환경에서 관리합니다.
- 본 프로젝트는 학습 및 시연을 목적으로 구현한 로컬 개발 환경입니다.

## 8. 프로젝트 목적

본 프로젝트는 SSO 인증 구조와 SHA-256 해시 기반 무결성 검사, ECDSA 전자서명 기술을 직접 구현하고 테스트하는 것을 목적으로 합니다.
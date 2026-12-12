
import base64
import hashlib
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec


# 프로젝트 최상위 폴더
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# 키 파일 저장 위치
KEY_DIR = PROJECT_ROOT / "keys"
PRIVATE_KEY_PATH = KEY_DIR / "private_key.pem"
PUBLIC_KEY_PATH = KEY_DIR / "public_key.pem"


def ensure_key_pair():
    """ECDSA 공개키와 개인키 생성"""

    KEY_DIR.mkdir(parents=True, exist_ok=True)

    # 두 키가 모두 없다면 새로 생성
    if not PRIVATE_KEY_PATH.exists() and not PUBLIC_KEY_PATH.exists():

        private_key = ec.generate_private_key(
            ec.SECP256R1()
        )

        # 개인키 저장
        private_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption(),
        )

        PRIVATE_KEY_PATH.write_bytes(private_pem)

        # 공개키 저장
        public_key = private_key.public_key()

        public_pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )

        PUBLIC_KEY_PATH.write_bytes(public_pem)

    # 두 파일 중 하나만 존재하면 오류 처리
    elif (
        not PRIVATE_KEY_PATH.exists()
        or not PUBLIC_KEY_PATH.exists()
    ):
        raise RuntimeError(
            "공개키와 개인키 파일을 모두 확인해 주세요."
        )


def load_private_key():
    """저장된 개인키 불러오기"""

    ensure_key_pair()

    return serialization.load_pem_private_key(
        PRIVATE_KEY_PATH.read_bytes(),
        password=None,
    )


def load_public_key():
    """저장된 공개키 불러오기"""

    ensure_key_pair()

    return serialization.load_pem_public_key(
        PUBLIC_KEY_PATH.read_bytes()
    )


def sign_report(report_text):
    """보고서 SHA-256 해시 계산 및 ECDSA 서명"""

    report_bytes = report_text.encode("utf-8")

    # 보고서 해시 계산
    report_hash = hashlib.sha256(report_bytes).hexdigest()

    # 개인키 불러오기
    private_key = load_private_key()

    # ECDSA 전자서명 생성
    signature = private_key.sign(
        report_bytes,
        ec.ECDSA(hashes.SHA256()),
    )

    # 데이터베이스 저장을 위해 Base64 변환
    signature_base64 = base64.b64encode(
        signature
    ).decode("utf-8")

    return report_hash, signature_base64


def verify_report(report_text, signature_base64):
    """공개키를 사용하여 전자서명 검증"""

    report_bytes = report_text.encode("utf-8")

    try:
        # Base64 서명을 원래 형식으로 변환
        signature = base64.b64decode(
            signature_base64,
            validate=True,
        )

        # 공개키 불러오기
        public_key = load_public_key()

        # 전자서명 검증
        public_key.verify(
            signature,
            report_bytes,
            ec.ECDSA(hashes.SHA256()),
        )

        return True

    except (InvalidSignature, ValueError):
        return False

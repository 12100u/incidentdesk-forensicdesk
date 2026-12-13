
import base64
from pathlib import Path

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec


# 프로젝트 경로
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# ForensicDesk만 사용하는 개인키 경로
PRIVATE_KEY_PATH = PROJECT_ROOT / "keys" / "private_key.pem"

# IncidentDesk에서 사용할 공개키 경로
PUBLIC_KEY_PATH = (
    PROJECT_ROOT / "incidentdesk" / "public_key.pem"
)


def load_or_create_private_key():
    """기존 개인키를 사용하고, 없으면 새로 생성"""

    PRIVATE_KEY_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if PRIVATE_KEY_PATH.exists():
        return serialization.load_pem_private_key(
            PRIVATE_KEY_PATH.read_bytes(),
            password=None
        )

    private_key = ec.generate_private_key(
        ec.SECP256R1()
    )

    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )

    PRIVATE_KEY_PATH.write_bytes(private_pem)

    return private_key


def publish_public_key(private_key):
    """개인키에서 공개키를 추출하여 IncidentDesk에 전달"""

    public_key = private_key.public_key()

    public_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )

    PUBLIC_KEY_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    PUBLIC_KEY_PATH.write_bytes(public_pem)


def sign_report(report_text):
    """보고서 SHA-256 해시 계산 및 ECDSA 서명"""

    private_key = load_or_create_private_key()

    # 공개키는 별도 파일로 제공
    publish_public_key(private_key)

    report_bytes = report_text.encode("utf-8")

    # SHA-256 해시 계산
    report_hash = __import__("hashlib").sha256(
        report_bytes
    ).hexdigest()

    # 개인키로 전자서명 생성
    signature = private_key.sign(
        report_bytes,
        ec.ECDSA(hashes.SHA256())
    )

    signature_base64 = base64.b64encode(
        signature
    ).decode("utf-8")

    return report_hash, signature_base64

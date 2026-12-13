
import base64
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec


# IncidentDesk 폴더에 있는 공개키만 사용
PUBLIC_KEY_PATH = (
    Path(__file__).resolve().parent / "public_key.pem"
)


def load_public_key():
    """IncidentDesk의 공개키 불러오기"""

    if not PUBLIC_KEY_PATH.is_file():
        raise FileNotFoundError(
            "공개키가 없습니다. ForensicDesk에서 "
            "전자서명을 먼저 생성해 주세요."
        )

    return serialization.load_pem_public_key(
        PUBLIC_KEY_PATH.read_bytes()
    )


def verify_report(report_text, signature_base64):
    """공개키를 이용한 ECDSA 전자서명 검증"""

    try:
        signature = base64.b64decode(
            signature_base64,
            validate=True
        )

        public_key = load_public_key()

        public_key.verify(
            signature,
            report_text.encode("utf-8"),
            ec.ECDSA(hashes.SHA256())
        )

        return True

    except (InvalidSignature, ValueError, TypeError):
        return False

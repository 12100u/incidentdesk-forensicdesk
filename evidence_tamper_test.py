
import hashlib
import hmac

from pathlib import Path
from shared.database import get_db_connection


connection = get_db_connection()

try:
    incident = connection.execute(
        """
        SELECT evidence_stored_name, evidence_sha256
        FROM incidents
        WHERE evidence_stored_name IS NOT NULL
        ORDER BY id DESC
        LIMIT 1
        """
    ).fetchone()
finally:
    connection.close()


if incident is None:
    print("증거 파일이 없습니다.")
    raise SystemExit


project_root = Path(__file__).resolve().parent
file_path = (
    project_root / "uploads" / "evidence"
    / incident["evidence_stored_name"]
)

if not file_path.is_file():
    print("증거 파일을 찾을 수 없습니다.")
    raise SystemExit


# 원본 파일 읽기
original_content = file_path.read_bytes()

# 원본 내용을 변경하지 않고 메모리에서 변조
tampered_content = (
    original_content + b"\n[TAMPER TEST]"
)

# 변조된 내용의 SHA-256 계산
tampered_hash = hashlib.sha256(
    tampered_content
).hexdigest()

# 등록 당시 해시와 비교
is_valid = hmac.compare_digest(
    incident["evidence_sha256"],
    tampered_hash
)

print("========== 증거 파일 변조 테스트 ==========")
print(f"원본 파일: {incident['evidence_stored_name']}")
print(f"SHA-256 일치 여부: {is_valid}")

if not is_valid:
    print("\n테스트 성공! 증거 파일 변조를 감지했습니다.")
else:
    print("\n테스트 확인 필요!")

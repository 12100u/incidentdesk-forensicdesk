
import hashlib
import hmac

from shared.database import get_db_connection
from incidentdesk.crypto_verify import verify_report


# 데이터베이스에서 전자서명이 생성된 보고서 가져오기
connection = get_db_connection()

try:
    incident = connection.execute(
        """
        SELECT id, analysis_report, report_sha256, report_signature
        FROM incidents
        WHERE report_signature IS NOT NULL
        ORDER BY id DESC
        LIMIT 1
        """
    ).fetchone()
finally:
    connection.close()


if incident is None:
    print("전자서명이 생성된 보고서가 없습니다.")
    raise SystemExit


# 기존 보고서 내용
original_report = incident["analysis_report"]
original_hash = incident["report_sha256"]
signature = incident["report_signature"]


# 변조 상황을 가정해 보고서 내용에 문장 추가
tampered_report = original_report + "\n[변조 테스트] 보고서 내용 변경"


# 변경된 보고서의 SHA-256 계산
tampered_hash = hashlib.sha256(
    tampered_report.encode("utf-8")
).hexdigest()


# 기존 해시와 비교
hash_valid = hmac.compare_digest(
    original_hash,
    tampered_hash
)


# 기존 전자서명으로 변경된 보고서 검증
signature_valid = verify_report(
    tampered_report,
    signature
)


print("========== 보고서 변조 테스트 ==========")
print(f"사고 번호: {incident['id']}")
print(f"SHA-256 일치 여부: {hash_valid}")
print(f"ECDSA 서명 검증 결과: {signature_valid}")

if not hash_valid and not signature_valid:
    print("\n테스트 성공! 보고서 변조를 감지했습니다.")
else:
    print("\n테스트 확인 필요!")

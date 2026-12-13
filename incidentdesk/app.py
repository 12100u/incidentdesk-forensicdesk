
import hashlib
import hmac
import uuid
from pathlib import Path

from flask import (
    redirect,
    render_template,
    request,
    session,
    flash,
    url_for,
)
from werkzeug.utils import secure_filename

from shared.auth import create_app
from shared.database import get_db_connection, init_db
from incidentdesk.crypto_verify import verify_report


# IncidentDesk 생성
app = create_app(
    app_title="IncidentDesk",
    client_id_env="INCIDENT_CLIENT_ID",
    client_secret_env="INCIDENT_CLIENT_SECRET",
    session_cookie_name="incidentdesk_session",
    peer_url="http://localhost:5001",
)

# templates 폴더
BASE_DIR = Path(__file__).resolve().parent
app.template_folder = str(BASE_DIR / "templates")

# 증거 파일 저장 폴더
PROJECT_ROOT = BASE_DIR.parent
UPLOAD_FOLDER = PROJECT_ROOT / "uploads" / "evidence"
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


def calculate_sha256(file_path):
    """증거 파일의 SHA-256 해시 계산"""
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        while True:
            chunk = file.read(8192)

            if not chunk:
                break

            sha256.update(chunk)

    return sha256.hexdigest()


@app.route("/incidents", methods=["GET", "POST"])
def incidents():
    if not session.get("user"):
        return redirect(url_for("login"))

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        severity = request.form.get("severity", "보통")

        allowed_severities = ["낮음", "보통", "높음", "긴급"]

        if not title:
            flash("사고 제목을 입력해 주세요.")
            return redirect(url_for("incidents"))

        if severity not in allowed_severities:
            severity = "보통"

        evidence = request.files.get("evidence")

        original_name = None
        stored_name = None
        evidence_hash = None

        if evidence and evidence.filename:
            original_name = secure_filename(evidence.filename)

            if not original_name:
                flash("올바른 파일 이름을 확인해 주세요.")
                return redirect(url_for("incidents"))

            extension = Path(original_name).suffix.lower()
            stored_name = uuid.uuid4().hex + extension

            save_path = UPLOAD_FOLDER / stored_name
            evidence.save(save_path)

            evidence_hash = calculate_sha256(save_path)

        connection = get_db_connection()

        try:
            connection.execute(
                """
                INSERT INTO incidents (
                    title,
                    description,
                    severity,
                    evidence_original_name,
                    evidence_stored_name,
                    evidence_sha256
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    title,
                    description,
                    severity,
                    original_name,
                    stored_name,
                    evidence_hash,
                ),
            )

            connection.commit()

        finally:
            connection.close()

        flash("보안 사고가 성공적으로 등록되었습니다!")
        return redirect(url_for("incidents"))

    connection = get_db_connection()

    try:
        incident_list = connection.execute(
            "SELECT * FROM incidents ORDER BY id DESC"
        ).fetchall()

    finally:
        connection.close()

    return render_template(
        "incidents.html",
        incidents=incident_list,
    )


@app.route("/verify-report/<int:incident_id>", methods=["POST"])
def verify_signed_report(incident_id):
    """ECDSA 전자서명과 보고서 해시 검증"""

    if not session.get("user"):
        return redirect(url_for("login"))

    connection = get_db_connection()

    try:
        incident = connection.execute(
            """
            SELECT
                analysis_report,
                report_sha256,
                report_signature
            FROM incidents
            WHERE id = ?
            """,
            (incident_id,),
        ).fetchone()

    finally:
        connection.close()

    if incident is None:
        flash("해당 사고를 찾을 수 없습니다.")
        return redirect(url_for("incidents"))

    report_text = incident["analysis_report"]
    saved_hash = incident["report_sha256"]
    signature = incident["report_signature"]

    if not report_text or not saved_hash or not signature:
        flash("검증할 전자서명 보고서가 없습니다.")
        return redirect(url_for("incidents"))

    # 현재 보고서의 SHA-256 다시 계산
    current_hash = hashlib.sha256(
        report_text.encode("utf-8")
    ).hexdigest()

    # 저장된 해시와 현재 해시 비교
    hash_valid = hmac.compare_digest(
        saved_hash,
        current_hash,
    )

    # 공개키를 사용하여 ECDSA 서명 검증
    signature_valid = verify_report(
        report_text,
        signature,
    )

    if hash_valid and signature_valid:
        flash(
            "검증 성공! 보고서의 무결성과 ECDSA 전자서명이 확인되었습니다."
        )
    else:
        flash(
            "검증 실패! 보고서 또는 전자서명을 확인해 주세요."
        )

    return redirect(url_for("incidents"))


# 데이터베이스 초기화
init_db()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)

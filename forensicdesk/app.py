
import hashlib
import hmac
from pathlib import Path

from flask import (
    redirect,
    render_template,
    session,
    flash,
    url_for,
    request,
)

from shared.auth import create_app
from shared.database import get_db_connection, init_db
from forensicdesk.crypto_sign import sign_report

# ForensicDesk 생성
app = create_app(
    app_title="ForensicDesk",
    client_id_env="FORENSIC_CLIENT_ID",
    client_secret_env="FORENSIC_CLIENT_SECRET",
    session_cookie_name="forensicdesk_session",
    peer_url="http://localhost:5000",
)

# templates 폴더 위치
BASE_DIR = Path(__file__).resolve().parent
app.template_folder = str(BASE_DIR / "templates")

# IncidentDesk와 공유하는 증거 파일 폴더
PROJECT_ROOT = BASE_DIR.parent
UPLOAD_FOLDER = PROJECT_ROOT / "uploads" / "evidence"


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


@app.route("/cases")
def cases():
    if not session.get("user"):
        return redirect(url_for("login"))

    connection = get_db_connection()

    try:
        incident_list = connection.execute(
            "SELECT * FROM incidents ORDER BY id DESC"
        ).fetchall()
    finally:
        connection.close()

    return render_template(
        "cases.html",
        incidents=incident_list,
    )


@app.route("/verify/<int:incident_id>", methods=["POST"])
def verify_evidence(incident_id):
    if not session.get("user"):
        return redirect(url_for("login"))

    connection = get_db_connection()

    try:
        incident = connection.execute(
            "SELECT * FROM incidents WHERE id = ?",
            (incident_id,),
        ).fetchone()
    finally:
        connection.close()

    if incident is None:
        flash("해당 사고를 찾을 수 없습니다.")
        return redirect(url_for("cases"))

    stored_name = incident["evidence_stored_name"]
    original_hash = incident["evidence_sha256"]

    if not stored_name or not original_hash:
        flash("검사할 증거 파일이 등록되어 있지 않습니다.")
        return redirect(url_for("cases"))

    upload_folder = UPLOAD_FOLDER.resolve()
    file_path = (UPLOAD_FOLDER / stored_name).resolve()

    if file_path.parent != upload_folder:
        flash("올바르지 않은 증거 파일 경로입니다.")
        return redirect(url_for("cases"))

    if not file_path.is_file():
        flash("증거 파일을 찾을 수 없습니다.")
        return redirect(url_for("cases"))

    current_hash = calculate_sha256(file_path)

    if hmac.compare_digest(original_hash, current_hash):
        flash("무결성 검사 성공! 증거 파일이 변경되지 않았습니다.")
    else:
        flash("무결성 검사 실패! 증거 파일이 변경되었을 가능성이 있습니다.")

    return redirect(url_for("cases"))


@app.route("/report/<int:incident_id>", methods=["GET", "POST"])
def report(incident_id):
    if not session.get("user"):
        return redirect(url_for("login"))

    connection = get_db_connection()

    try:
        incident = connection.execute(
            "SELECT * FROM incidents WHERE id = ?",
            (incident_id,),
        ).fetchone()

        if incident is None:
            flash("해당 사고를 찾을 수 없습니다.")
            return redirect(url_for("cases"))

        if request.method == "POST":
            report_text = request.form.get("report", "")

            if not report_text.strip():
                flash("분석 보고서 내용을 입력해 주세요.")
                return redirect(url_for("report", incident_id=incident_id))

            # SHA-256 해시 계산 및 ECDSA 전자서명 생성
            report_hash, signature = sign_report(report_text)

            # 보고서, 해시, 전자서명을 데이터베이스에 저장
            connection.execute(
                """
                UPDATE incidents
                SET
                    analysis_report = ?,
                    report_sha256 = ?,
                    report_signature = ?,
                    signed_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (
                    report_text,
                    report_hash,
                    signature,
                    incident_id,
                ),
            )

            connection.commit()

            flash("분석 보고서 저장 및 ECDSA 전자서명이 완료되었습니다!")
            return redirect(url_for("report", incident_id=incident_id))

    finally:
        connection.close()

    # 보고서 작성 화면 표시
    connection = get_db_connection()

    try:
        incident = connection.execute(
            "SELECT * FROM incidents WHERE id = ?",
            (incident_id,),
        ).fetchone()
    finally:
        connection.close()

    return render_template(
        "report.html",
        incident=incident,
    )


# 데이터베이스 초기화
init_db()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=True)

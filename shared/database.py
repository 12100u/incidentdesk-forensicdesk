
import sqlite3
from pathlib import Path


# 프로젝트 최상위 폴더
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# 데이터베이스 파일 위치
DB_PATH = PROJECT_ROOT / "shared" / "incidentdesk.db"


def get_db_connection():
    """데이터베이스 연결"""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    """테이블 생성 및 필요한 컬럼 추가"""
    connection = get_db_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS incidents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                severity TEXT NOT NULL DEFAULT '보통',
                status TEXT NOT NULL DEFAULT '접수',
                evidence_original_name TEXT,
                evidence_stored_name TEXT,
                evidence_sha256 TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 기존 데이터베이스에도 보고서 컬럼 추가
        existing_columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(incidents)"
            ).fetchall()
        }

        new_columns = {
            "analysis_report": "TEXT",
            "report_sha256": "TEXT",
            "report_signature": "TEXT",
            "signed_at": "TEXT",
        }

        for column_name, column_type in new_columns.items():
            if column_name not in existing_columns:
                connection.execute(
                    f"ALTER TABLE incidents ADD COLUMN "
                    f"{column_name} {column_type}"
                )

        connection.commit()

    finally:
        connection.close()

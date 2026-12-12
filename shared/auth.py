
import os
from pathlib import Path
from html import escape
from urllib.parse import urlencode, urlsplit

from authlib.integrations.flask_client import OAuth
from dotenv import load_dotenv
from flask import Flask, redirect, session, url_for, request


PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


def create_app(
    app_title,
    client_id_env,
    client_secret_env,
    session_cookie_name,
    peer_url,
):
    app = Flask(__name__)

    app.secret_key = os.getenv("FLASK_SECRET_KEY")
    app.config["SESSION_COOKIE_NAME"] = session_cookie_name
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    keycloak_server = os.getenv("KEYCLOAK_SERVER")
    realm = os.getenv("KEYCLOAK_REALM")
    client_id = os.getenv(client_id_env)
    client_secret = os.getenv(client_secret_env)

    if not all([
        app.secret_key,
        keycloak_server,
        realm,
        client_id,
        client_secret,
        peer_url,
    ]):
        raise RuntimeError(".env 설정을 확인해 주세요.")

    oauth = OAuth(app)

    oauth.register(
        name="keycloak",
        client_id=client_id,
        client_secret=client_secret,
        server_metadata_url=(
            f"{keycloak_server.rstrip('/')}/realms/{realm}"
            "/.well-known/openid-configuration"
        ),
        client_kwargs={"scope": "openid profile email"},
    )

    @app.route("/")
    def home():
        user = session.get("user")

        if user:
            username = escape(user.get("username", ""))
            name = escape(user.get("name", ""))
            email = escape(user.get("email", ""))

            return f"""
            <h1>{app_title}</h1>
            <h2>로그인 성공!</h2>
            <p>사용자 이름: {username}</p>
            <p>이름: {name}</p>
            <p>이메일: {email}</p>
            <a href="/logout">로그아웃</a>
            """

        return f"""
        <h1>{app_title}</h1>
        <p>로그인이 필요합니다.</p>
        <a href="/login">Keycloak 로그인</a>
        """

    @app.route("/login")
    def login():
        redirect_uri = url_for("auth_callback", _external=True)
        return oauth.keycloak.authorize_redirect(redirect_uri)

    @app.route("/callback")
    def auth_callback():
        token = oauth.keycloak.authorize_access_token()
        userinfo = token.get("userinfo")

        if not userinfo:
            return "사용자 정보를 가져오지 못했습니다.", 400

        session.clear()
        session["user"] = {
            "username": userinfo.get("preferred_username", ""),
            "name": userinfo.get("name", ""),
            "email": userinfo.get("email", ""),
        }

        return redirect(url_for("home"))

    # 다른 웹사이트의 세션을 삭제하고 다음 단계로 이동
    @app.route("/logout-local")
    def logout_local():
        session.clear()

        return_to = request.args.get("return_to", "")

        metadata = oauth.keycloak.load_server_metadata()
        logout_endpoint = metadata.get("end_session_endpoint")

        # Keycloak 로그아웃 주소가 맞는지 확인
        if not logout_endpoint or not return_to:
            return "로그아웃 주소가 올바르지 않습니다.", 400

        target = urlsplit(return_to)
        allowed = urlsplit(logout_endpoint)

        if (
            target.scheme,
            target.netloc,
            target.path
        ) != (
            allowed.scheme,
            allowed.netloc,
            allowed.path
        ):
            return "허용되지 않은 로그아웃 주소입니다.", 400

        response = redirect(return_to)
        response.headers["Cache-Control"] = "no-store"
        return response

    # 통합 로그아웃
    @app.route("/logout")
    def logout():
        # 현재 웹사이트의 세션 삭제
        session.clear()

        metadata = oauth.keycloak.load_server_metadata()
        logout_endpoint = metadata.get("end_session_endpoint")

        if not logout_endpoint:
            return redirect(url_for("home"))

        # Keycloak 로그아웃 이후 돌아올 주소
        params = {
            "client_id": client_id,
            "post_logout_redirect_uri": url_for(
                "home", _external=True
            ),
        }

        keycloak_logout_url = (
            f"{logout_endpoint}?{urlencode(params)}"
        )

        # 상대 웹사이트의 로그아웃 주소로 이동
        peer_logout_url = (
            f"{peer_url.rstrip('/')}/logout-local?"
            f"{urlencode({'return_to': keycloak_logout_url})}"
        )

        return redirect(peer_logout_url)

    return app

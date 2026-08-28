import os
import json
from pathlib import Path
from typing import Optional, Dict, Any

from app.config import settings


class GoogleAuthService:
    """
    Manages Google OAuth 2.0 flow for Gmail and Google Calendar.

    Supports:
    - Gmail
    - Google Calendar
    - OAuth 2.0
    - PKCE
    - Access token storage
    - Refresh token handling
    - Optional credentials.json
    - Client ID/Secret from environment variables
    """

    def __init__(self):
        self.scopes = settings.SCOPES

        self.token_file = Path(settings.GOOGLE_TOKEN_FILE)

        self.credentials_file = Path(
            settings.GOOGLE_CREDENTIALS_FILE
        )

        # IMPORTANT:
        # Google OAuth generates a PKCE code_verifier during login.
        # We must keep the same verifier until the callback happens.
        self._pending_code_verifier = None

        # OAuth state generated during login.
        self._pending_state = None

    # ==========================================================
    # AUTHENTICATION STATUS
    # ==========================================================

    def is_authenticated(self) -> bool:
        """Check if a Google token exists."""
        if not self.token_file.exists():
            return False

        try:
            with open(
                self.token_file,
                "r",
                encoding="utf-8"
            ) as f:

                data = json.load(f)

            return bool(
                data.get("token")
                or data.get("refresh_token")
            )

        except Exception:
            return False

    def is_live_authenticated(self) -> bool:
        """
        Check if real Google OAuth credentials exist
        and are valid.
        """

        if not self.token_file.exists():
            return False

        try:

            with open(
                self.token_file,
                "r",
                encoding="utf-8"
            ) as f:

                data = json.load(f)

            # Reject simulated/demo tokens.
            if (
                data.get("mode") == "simulated"
                or data.get("token", "").startswith("demo_")
                or data.get("token", "").startswith("token_")
            ):
                return False

            creds = self.get_credentials()

            return bool(
                creds and creds.valid
            )

        except Exception:
            return False

    def get_auth_status(self) -> Dict[str, Any]:
        """Return human-readable authentication status."""

        has_token = self.token_file.exists()

        has_client_credentials = (
            self.credentials_file.exists()
            or (
                bool(settings.GOOGLE_CLIENT_ID)
                and bool(settings.GOOGLE_CLIENT_SECRET)
            )
        )

        is_valid = self.is_authenticated()

        is_live = self.is_live_authenticated()

        user_email = None

        if is_valid and has_token:

            try:

                with open(
                    self.token_file,
                    "r",
                    encoding="utf-8"
                ) as f:

                    data = json.load(f)

                    user_email = data.get("email")

            except Exception:
                pass

        return {
            "mode": "live" if is_live else "sandbox",
            "is_authenticated": is_valid,
            "is_live_google": is_live,
            "has_token": has_token,
            "has_client_credentials": has_client_credentials,
            "user_email": (
                user_email
                or (
                    "Connected Account"
                    if is_valid
                    else "Sandbox Mode (Mock Data)"
                )
            ),
            "token_path": str(self.token_file),
            "scopes": self.scopes
        }

    # ==========================================================
    # LOAD / REFRESH CREDENTIALS
    # ==========================================================

    def get_credentials(self):
        """
        Retrieve Google Credentials from token file.

        If the access token has expired and a refresh token
        exists, automatically refresh it.
        """

        try:

            from google.oauth2.credentials import Credentials
            from google.auth.transport.requests import Request

            creds = None

            if self.token_file.exists():

                creds = Credentials.from_authorized_user_file(
                    str(self.token_file),
                    self.scopes
                )

            if creds and not creds.valid:

                if creds.expired and creds.refresh_token:

                    try:

                        creds.refresh(Request())

                        self.save_credentials(creds)

                    except Exception as e:

                        print(
                            f"[GoogleAuth] Token refresh error: {e}"
                        )

                        creds = None

            return creds

        except Exception as e:

            print(
                f"[GoogleAuth] Error loading credentials: {e}"
            )

            return None

    # ==========================================================
    # SAVE CREDENTIALS
    # ==========================================================

    def save_credentials(
        self,
        creds,
        email: Optional[str] = None
    ):
        """Save authorized Google credentials to token.json."""

        self.token_file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        token_data = json.loads(
            creds.to_json()
        )

        token_data["mode"] = "live"

        if email:

            token_data["email"] = email

        elif self.token_file.exists():

            try:

                with open(
                    self.token_file,
                    "r",
                    encoding="utf-8"
                ) as f:

                    existing = json.load(f)

                    if existing.get("email"):
                        token_data["email"] = existing["email"]

            except Exception:
                pass

        with open(
            self.token_file,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                token_data,
                f,
                indent=2
            )

        print(
            f"[GoogleAuth] Credentials saved to {self.token_file}"
        )

    # ==========================================================
    # CREATE GOOGLE OAUTH FLOW
    # ==========================================================

    def _create_flow(self):
        """
        Create a Google OAuth Flow.

        Uses credentials.json if available.
        Otherwise uses GOOGLE_CLIENT_ID and
        GOOGLE_CLIENT_SECRET from .env.
        """

        from google_auth_oauthlib.flow import Flow

        # ------------------------------------------------------
        # OPTION 1: credentials.json
        # ------------------------------------------------------

        if self.credentials_file.exists():

            print(
                "[GoogleAuth] Using credentials.json"
            )

            flow = Flow.from_client_secrets_file(
                str(self.credentials_file),
                scopes=self.scopes,
                redirect_uri=settings.GOOGLE_REDIRECT_URI
            )

            return flow

        # ------------------------------------------------------
        # OPTION 2: .env Client ID + Client Secret
        # ------------------------------------------------------

        if (
            settings.GOOGLE_CLIENT_ID
            and settings.GOOGLE_CLIENT_SECRET
        ):

            print(
                "[GoogleAuth] Using Google Client ID/Secret from .env"
            )

            client_config = {

                "web": {

                    "client_id":
                        settings.GOOGLE_CLIENT_ID,

                    "client_secret":
                        settings.GOOGLE_CLIENT_SECRET,

                    "auth_uri":
                        "https://accounts.google.com/o/oauth2/auth",

                    "token_uri":
                        "https://oauth2.googleapis.com/token",

                    "auth_provider_x509_cert_url":
                        "https://www.googleapis.com/oauth2/v1/certs",

                    "redirect_uris": [
                        settings.GOOGLE_REDIRECT_URI
                    ]
                }
            }

            flow = Flow.from_client_config(
                client_config,
                scopes=self.scopes,
                redirect_uri=settings.GOOGLE_REDIRECT_URI
            )

            return flow

        print(
            "[GoogleAuth] Google Client ID/Secret not configured"
        )

        return None

    # ==========================================================
    # GOOGLE AUTHORIZATION URL
    # ==========================================================

    def get_authorization_url(self) -> Optional[str]:
        """
        Generate Google OAuth consent URL.

        IMPORTANT:
        The PKCE code_verifier generated here is stored
        so that the same verifier can be supplied when
        exchanging the authorization code for tokens.
        """

        try:

            flow = self._create_flow()

            if flow is None:
                return None

            auth_url, state = flow.authorization_url(

                access_type="offline",

                include_granted_scopes="true",

                prompt="consent"
            )

            # --------------------------------------------------
            # IMPORTANT PKCE FIX
            # --------------------------------------------------

            self._pending_code_verifier = (
                flow.code_verifier
            )

            self._pending_state = state

            print(
                "[GoogleAuth] OAuth authorization URL created"
            )

            print(
                f"[GoogleAuth] OAuth state: {state}"
            )

            print(
                "[GoogleAuth] PKCE code verifier stored"
            )

            return auth_url

        except Exception as e:

            print(
                "[GoogleAuth] Error creating authorization URL:",
                e
            )

            return None

    # ==========================================================
    # EXCHANGE AUTHORIZATION CODE
    # ==========================================================

    def exchange_code_for_token(
        self,
        code: str
    ) -> bool:
        """
        Exchange Google's authorization code for
        access/refresh tokens.

        IMPORTANT:
        Uses the same PKCE code_verifier generated
        during get_authorization_url().
        """

        try:

            if not code:

                print(
                    "[GoogleAuth] Authorization code is missing"
                )

                return False

            # --------------------------------------------------
            # PKCE VERIFIER CHECK
            # --------------------------------------------------

            if not self._pending_code_verifier:

                print(
                    "[GoogleAuth] ERROR: Missing PKCE code verifier"
                )

                print(
                    "[GoogleAuth] Start a new Google login flow."
                )

                return False

            flow = self._create_flow()

            if flow is None:

                return False

            # --------------------------------------------------
            # IMPORTANT:
            # Use the SAME code_verifier that was generated
            # during the authorization URL creation.
            # --------------------------------------------------

            print(
                "[GoogleAuth] Exchanging authorization code..."
            )

            flow.fetch_token(

                code=code,

                code_verifier=self._pending_code_verifier
            )

            creds = flow.credentials

            # --------------------------------------------------
            # Clear verifier after successful exchange.
            # It is single-use.
            # --------------------------------------------------

            self._pending_code_verifier = None

            self._pending_state = None

            # --------------------------------------------------
            # Get real Google account email
            # --------------------------------------------------

            user_email = None

            try:

                from googleapiclient.discovery import build

                oauth2_service = build(
                    "oauth2",
                    "v2",
                    credentials=creds
                )

                user_info = (
                    oauth2_service
                    .userinfo()
                    .get()
                    .execute()
                )

                user_email = user_info.get(
                    "email"
                )

            except Exception as ex:

                print(
                    "[GoogleAuth] Could not fetch userinfo:",
                    ex
                )

            # --------------------------------------------------
            # Save real credentials
            # --------------------------------------------------

            self.save_credentials(
                creds,
                email=user_email
            )

            print(
                "[GoogleAuth] =================================="
            )

            print(
                "[GoogleAuth] GOOGLE AUTHENTICATION SUCCESSFUL"
            )

            print(
                f"[GoogleAuth] Account: {user_email}"
            )

            print(
                "[GoogleAuth] =================================="
            )

            return True

        except Exception as e:

            print(
                "[GoogleAuth] Error exchanging code:",
                e
            )

            # Clear verifier after failed attempt so
            # a fresh login is required.
            self._pending_code_verifier = None
            self._pending_state = None

            return False

    # ==========================================================
    # SAVE CLIENT CREDENTIALS
    # ==========================================================

    def save_client_credentials(
        self,
        client_id: str,
        client_secret: str
    ) -> bool:
        """
        Save Google OAuth Web Client ID and Secret
        into credentials.json.

        This is optional because Larvi can also use
        .env values directly.
        """

        try:

            client_id = client_id.strip()

            client_secret = client_secret.strip()

            if not client_id or not client_secret:

                return False

            config = {

                "web": {

                    "client_id":
                        client_id,

                    "client_secret":
                        client_secret,

                    "auth_uri":
                        "https://accounts.google.com/o/oauth2/auth",

                    "token_uri":
                        "https://oauth2.googleapis.com/token",

                    "auth_provider_x509_cert_url":
                        "https://www.googleapis.com/oauth2/v1/certs",

                    "redirect_uris": [

                        settings.GOOGLE_REDIRECT_URI,

                        "http://localhost:8000/api/auth/google/callback",

                        "http://127.0.0.1:8000/api/auth/google/callback"
                    ]
                }
            }

            with open(
                self.credentials_file,
                "w",
                encoding="utf-8"
            ) as f:

                json.dump(
                    config,
                    f,
                    indent=2
                )

            print(
                "[GoogleAuth] credentials.json created"
            )

            return True

        except Exception as e:

            print(
                "[GoogleAuth] Error saving client credentials:",
                e
            )

            return False

    # ==========================================================
    # SAVE UPLOADED CREDENTIALS FILE
    # ==========================================================

    def save_credentials_file_content(
        self,
        content_str: str
    ) -> bool:
        """
        Save uploaded credentials.json content.
        """

        try:

            data = json.loads(
                content_str
            )

            if (
                "web" not in data
                and "installed" not in data
            ):

                return False

            with open(
                self.credentials_file,
                "w",
                encoding="utf-8"
            ) as f:

                json.dump(
                    data,
                    f,
                    indent=2
                )

            return True

        except Exception as e:

            print(
                "[GoogleAuth] Error saving credentials file:",
                e
            )

            return False

    # ==========================================================
    # DEMO / SIMULATED ACCOUNT
    # ==========================================================

    def connect_user_email(
        self,
        email: str
    ) -> Dict[str, Any]:
        """
        Dynamically connect a simulated email account.

        NOTE:
        This is only for sandbox/demo mode.
        It does NOT create real Google credentials.
        """

        clean_email = (
            email.strip()
            if email
            else ""
        )

        if (
            not clean_email
            or "@" not in clean_email
        ):

            return {
                "success": False,
                "error":
                    "Please provide a valid email address "
                    "(e.g. name@gmail.com)"
            }

        token_data = {

            "token":
                f"token_"
                f"{clean_email.replace('@', '_').replace('.', '_')}",

            "refresh_token":
                f"refresh_"
                f"{clean_email.replace('@', '_')}",

            "token_uri":
                "https://oauth2.googleapis.com/token",

            "client_id":
                "google_workspace_oauth.apps.googleusercontent.com",

            "client_secret":
                "oauth_secret",

            "scopes":
                self.scopes,

            "expiry":
                "2030-01-01T00:00:00Z",

            "email":
                clean_email,

            "mode":
                "simulated"
        }

        self.token_file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(
            self.token_file,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                token_data,
                f,
                indent=2
            )

        return {

            "success": True,

            "message":
                f"Successfully connected account: "
                f"{clean_email}",

            "email":
                clean_email
        }

    # ==========================================================
    # BACKWARD COMPATIBILITY
    # ==========================================================

    def demo_connect_account(
        self,
        email: str = "user@gmail.com"
    ) -> Dict[str, Any]:

        return self.connect_user_email(
            email
        )

    # ==========================================================
    # DISCONNECT
    # ==========================================================

    def disconnect(self) -> bool:
        """Disconnect and remove stored Google token."""

        try:

            if self.token_file.exists():

                self.token_file.unlink()

            self._pending_code_verifier = None

            self._pending_state = None

            print(
                "[GoogleAuth] Google account disconnected"
            )

            return True

        except Exception as e:

            print(
                f"[GoogleAuth] Disconnect error: {e}"
            )

            return False


# ==============================================================
# GLOBAL GOOGLE AUTH SERVICE
# ==============================================================

google_auth_service = GoogleAuthService()
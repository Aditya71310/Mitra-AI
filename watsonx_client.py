"""
IBM Watsonx.ai Granite Model Client
Calls the Watsonx REST API directly — no ibm-watsonx-ai SDK / pandas / numpy needed.
"""
import os
import json
import logging
import ssl
import urllib.request
import urllib.parse
import urllib.error
from typing import Generator

logger = logging.getLogger(__name__)

_IAM_TOKEN_URL = "https://iam.cloud.ibm.com/identity/token"


class WatsonxClient:
    """Singleton-style client for IBM Watsonx.ai Granite model."""

    def __init__(self):
        self._token: str = ""
        self._initialized = False
        self._ssl_ctx = ssl.create_default_context()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _initialize(self):
        """Validate config on first call — raises ValueError if keys missing."""
        if self._initialized:
            return

        api_key    = os.getenv("IBM_API_KEY")
        project_id = os.getenv("IBM_PROJECT_ID")

        if not api_key or api_key == "your_ibm_cloud_api_key_here":
            raise ValueError(
                "IBM_API_KEY is not set. Please copy .env.example to .env and add your key."
            )
        if not project_id or project_id == "your_watsonx_project_id_here":
            raise ValueError(
                "IBM_PROJECT_ID is not set. Please add your Watsonx project ID to .env."
            )

        self._initialized = True

    def _get_iam_token(self) -> str:
        """Fetch a fresh IAM bearer token using the API key."""
        api_key = os.getenv("IBM_API_KEY")
        data = urllib.parse.urlencode({
            "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
            "apikey": api_key,
        }).encode()
        req = urllib.request.Request(
            _IAM_TOKEN_URL,
            data=data,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        try:
            with urllib.request.urlopen(req, context=self._ssl_ctx, timeout=20) as resp:
                token_data = json.loads(resp.read())
            token = token_data.get("access_token", "")
            if not token:
                raise ValueError("IAM returned no access_token: " + str(token_data))
            return token
        except urllib.error.HTTPError as exc:
            body = exc.read().decode(errors="replace")
            raise RuntimeError(f"IAM token request failed ({exc.code}): {body}") from exc

    def _post(self, path: str, payload: dict) -> dict:
        """POST JSON to the Watsonx inference endpoint, refreshing token if needed."""
        self._initialize()

        url        = os.getenv("IBM_WATSONX_URL", "https://au-syd.ml.cloud.ibm.com")
        project_id = os.getenv("IBM_PROJECT_ID")
        model_id   = os.getenv("GRANITE_MODEL_ID", "ibm/granite-3-8b-instruct")

        payload.setdefault("model_id", model_id)
        payload.setdefault("project_id", project_id)

        body = json.dumps(payload).encode()

        # Refresh token on first call or if it has expired (retry once)
        for attempt in range(2):
            if not self._token:
                self._token = self._get_iam_token()

            req = urllib.request.Request(
                f"{url}{path}",
                data=body,
                headers={
                    "Authorization": f"Bearer {self._token}",
                    "Content-Type":  "application/json",
                },
            )
            try:
                with urllib.request.urlopen(req, context=self._ssl_ctx, timeout=60) as resp:
                    return json.loads(resp.read())
            except urllib.error.HTTPError as exc:
                if exc.code == 401 and attempt == 0:
                    # Token expired — fetch a new one and retry
                    self._token = ""
                    continue
                body_err = exc.read().decode(errors="replace")
                raise RuntimeError(f"Watsonx request failed ({exc.code}): {body_err}") from exc

    # ------------------------------------------------------------------
    # Public API (same interface as before)
    # ------------------------------------------------------------------

    def chat(self, system_prompt: str, messages: list[dict], user_message: str) -> str:
        """Send a chat message and return the assistant's response string."""
        context_messages = messages[-10:] if len(messages) > 10 else messages
        chat_messages = self._build_messages(system_prompt, context_messages, user_message)

        result = self._post(
            "/ml/v1/text/chat?version=2024-05-01",
            {"messages": chat_messages, "max_tokens": 1024},
        )
        return result["choices"][0]["message"]["content"].strip()

    def stream_chat(self, system_prompt: str, messages: list[dict], user_message: str) -> Generator[str, None, None]:
        """Streaming version — falls back to a single non-streaming call and yields the full response."""
        # The REST streaming endpoint requires chunked reading; yield the full response as one chunk
        # to keep compatibility with callers that iterate over this generator.
        yield self.chat(system_prompt, messages, user_message)

    @staticmethod
    def _build_messages(system_prompt: str, messages: list[dict], user_message: str) -> list[dict]:
        """Build an OpenAI-style messages list."""
        result = [{"role": "system", "content": system_prompt}]
        for msg in messages:
            result.append({"role": msg.get("role", "user"), "content": msg.get("content", "")})
        result.append({"role": "user", "content": user_message})
        return result

    def health_check(self) -> dict:
        """Quick connectivity test — returns status dict."""
        try:
            result = self._post(
                "/ml/v1/text/chat?version=2024-05-01",
                {"messages": [{"role": "user", "content": "Say OK"}], "max_tokens": 10},
            )
            test = result["choices"][0]["message"]["content"][:20]
            return {"status": "connected", "model": os.getenv("GRANITE_MODEL_ID"), "test": test}
        except Exception as exc:
            return {"status": "error", "message": str(exc)}


# Module-level singleton
watsonx = WatsonxClient()

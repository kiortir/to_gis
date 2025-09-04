import asyncio
import datetime
import httpx
from pydantic import BaseModel, Field


class Token(BaseModel):
    access_token: str
    # refresh_token: str

    expires_at: datetime.datetime = Field(
        default_factory=lambda: datetime.datetime.now()
        + datetime.timedelta(hours=1)
    )

    def is_expired(self) -> bool:
        return datetime.datetime.now() >= (
            self.expires_at - datetime.timedelta(minutes=1)
        )


class ExonDirectAuth(httpx.Auth):

    requires_response_body = True

    def __init__(
        self, username: str, password: str, client_id: str, realm: str
    ):
        self.username = username
        self.password = password
        self.client_id = client_id
        self.realm = realm

        self.token: Token | None = None
        self._async_lock = asyncio.Lock()

    def get_token_direct_request(
        self, request: httpx.Request
    ) -> httpx.Request:
        token_url = f"/auth/realms/{self.realm}/protocol/openid-connect/token"
        request_url = request.url.join(token_url)
        request = httpx.Request(
            method="POST",
            url=request_url,
            data=dict(
                client_id=self.client_id,
                username=self.username,
                password=self.password,
                grant_type="password",
            ),
        )
        return request

    async def async_auth_flow(self, request: httpx.Request):
        while self._async_lock.locked():
            await asyncio.sleep(1.0)

        if self.token is None or self.token.is_expired():
            async with self._async_lock:
                response: httpx.Response = (
                    yield self.get_token_direct_request(request)
                )
                content = await response.aread()
                self.token = Token.model_validate_json(content)
        request.headers["Authorization"] = f"Bearer {self.token.access_token}"
        yield request

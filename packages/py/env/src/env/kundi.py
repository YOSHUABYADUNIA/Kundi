"""Kundi's own settings: authentication of the app's members."""

from pydantic import Field

from env._base import BaseEnv


class Env(BaseEnv):
    # Signs the JWT sessions the API issues. Empty in development falls back to an
    # insecure fixed value; production must set it as a workspace secret.
    jwt_secret: str = Field(default="", alias="KUNDI_JWT_SECRET")
    # Session lifetime, in days.
    jwt_lifetime_days: int = Field(default=30, alias="KUNDI_JWT_LIFETIME_DAYS")


env = Env()

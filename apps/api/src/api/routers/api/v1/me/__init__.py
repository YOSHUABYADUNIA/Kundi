"""The member's own profile."""

from fastapi import Depends, params

from api.auth import authenticated

dependencies: tuple[params.Depends, ...] = authenticated

"""Organizations: list mine, create one, join one with a president's code."""

from fastapi import Depends, params

from api.auth import authenticated

dependencies: tuple[params.Depends, ...] = authenticated

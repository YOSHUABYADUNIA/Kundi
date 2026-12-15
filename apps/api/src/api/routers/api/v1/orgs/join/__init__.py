"""Joining an organization with a code the president generated."""

from fastapi import params

from api.auth import authenticated

dependencies: tuple[params.Depends, ...] = authenticated

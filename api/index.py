"""Vercel entry point: serves Kundi's FastAPI app, reached on /api/* (see vercel.json)."""

from api.main import app  # noqa: F401  Vercel's Python runtime serves the `app` variable.

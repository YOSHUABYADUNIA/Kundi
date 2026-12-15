"""The versioned API, served to the app's own members. Child packages declare access rules."""

from fastapi import params

from api.auth import authenticated

# Anonymous at this level: `v1/auth` must be reachable without a session. Every other child
# group re-declares the authenticated rule, so nothing else defaults to public.
dependencies: tuple[params.Depends, ...] = ()

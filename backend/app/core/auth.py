from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from uuid import UUID

import httpx

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient, PyJWTError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import (
    get_db,
    set_rls_identity,
    set_rls_organization,
    set_rls_user_email,
    set_rls_platform_admin,
)
from app.models import DemoAccessRequest, RolePermission, User

bearer_scheme = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class SupabaseIdentity:
    auth_user_id: UUID
    email: str
    access_token: str


@dataclass(frozen=True)
class AuthenticatedUser:
    identity: SupabaseIdentity
    profile: User


@lru_cache(maxsize=1)
def _jwks_client() -> PyJWKClient:
    if not settings.supabase_url:
        raise RuntimeError("SUPABASE_URL is not configured.")
    return PyJWKClient(f"{settings.supabase_url.rstrip('/')}/auth/v1/.well-known/jwks.json")


def _unauthorized() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="A valid Supabase access token is required.",
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_supabase_identity(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> SupabaseIdentity:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise _unauthorized()
    if not settings.supabase_url:
        raise HTTPException(status_code=503, detail="Authentication is not configured.")

    try:
        token = credentials.credentials
        header = jwt.get_unverified_header(token)
        algorithm = header.get("alg")
        if algorithm not in {"ES256", "RS256"}:
            raise _unauthorized()
        signing_key = _jwks_client().get_signing_key_from_jwt(token).key
        claims = jwt.decode(
            token,
            signing_key,
            algorithms=[algorithm],
            audience="authenticated",
            issuer=f"{settings.supabase_url.rstrip('/')}/auth/v1",
            options={"require": ["exp", "sub", "iss", "aud", "email"]},
        )
        email_claim = claims.get("email")
        if not isinstance(email_claim, str) or not email_claim.strip():
            raise _unauthorized()
        return SupabaseIdentity(
            auth_user_id=UUID(claims["sub"]),
            email=email_claim.strip().lower(),
            access_token=token,
        )
    except (PyJWTError, ValueError, KeyError, RuntimeError):
        raise _unauthorized() from None


def get_current_user(
    identity: SupabaseIdentity = Depends(get_supabase_identity),
    db: Session = Depends(get_db),
) -> AuthenticatedUser:
    # Bootstrap RLS using only the verified Supabase JWT subject.
    set_rls_identity(db, identity.auth_user_id)
    profile = db.scalar(select(User).where(User.auth_user_id == identity.auth_user_id))
    if profile is None:
        raise HTTPException(
            status_code=404,
            detail="No CompatFlow organization is linked to this account yet.",
        )
    if not profile.is_active:
        raise HTTPException(status_code=403, detail="This CompatFlow account is inactive.")
    if profile.email.lower() != identity.email:
        raise HTTPException(status_code=403, detail="The authenticated email does not match the authorized account.")
    # Tenant scope is derived from the trusted CompatFlow user row, never request input.
    set_rls_organization(db, profile.organization_id)
    set_rls_user_email(db, identity.email)
    allowed_emails = {email.strip().lower() for email in settings.platform_admin_email.split(",") if email.strip()}
    set_rls_platform_admin(db, identity.email in allowed_emails)
    return AuthenticatedUser(identity=identity, profile=profile)


def require_roles(*roles: str):
    allowed = frozenset(roles)

    def dependency(current: AuthenticatedUser = Depends(get_current_user)) -> AuthenticatedUser:
        if current.profile.role not in allowed:
            raise HTTPException(status_code=403, detail="You do not have permission to perform this action.")
        return current

    return dependency



def require_verified_supabase_email(identity: SupabaseIdentity) -> None:
    if not settings.supabase_anon_key:
        raise HTTPException(status_code=503, detail="Email verification checks are not configured.")
    try:
        response = httpx.get(
            f"{settings.supabase_url.rstrip('/')}/auth/v1/user",
            headers={
                "apikey": settings.supabase_anon_key,
                "Authorization": f"Bearer {identity.access_token}",
            },
            timeout=5.0,
        )
        response.raise_for_status()
        user_data = response.json()
    except (httpx.HTTPError, ValueError):
        raise HTTPException(status_code=503, detail="Could not verify the Supabase account status.") from None
    confirmed_at = user_data.get("email_confirmed_at")
    returned_email = str(user_data.get("email", "")).strip().lower()
    if not confirmed_at or returned_email != identity.email:
        raise HTTPException(status_code=403, detail="Verify your email address before continuing.")



def require_permission(permission: str):
    def dependency(
        current: AuthenticatedUser = Depends(get_current_user),
        db: Session = Depends(get_db),
    ) -> AuthenticatedUser:
        granted = db.scalar(
            select(RolePermission.id).where(
                RolePermission.role == current.profile.role,
                RolePermission.permission == permission,
            )
        )
        if granted is None:
            raise HTTPException(
                status_code=403,
                detail="You do not have permission to perform this action.",
            )
        return current

    return dependency


def get_active_plan(current: AuthenticatedUser, db: Session):
    """Subscriptions are not used; retained temporarily for legacy callers."""
    return None, None


def is_platform_admin(current: AuthenticatedUser) -> bool:
    """Return true only for the verified identity on the configured platform-admin allowlist."""
    allowed_emails = {email.strip().lower() for email in settings.platform_admin_email.split(",") if email.strip()}
    return current.identity.email.strip().lower() in allowed_emails


def require_plan_feature(feature: str):
    """Compatibility dependency: all authenticated organizations have product access."""
    return get_current_user


def require_demo_or_paid_access():
    """Allow full customer accounts; keep approval checks only for stateless demo accounts."""
    def dependency(
        current: AuthenticatedUser = Depends(get_current_user),
        db: Session = Depends(get_db),
    ) -> AuthenticatedUser:
        if getattr(current.profile, "account_type", "demo") != "demo":
            return current
        approved = db.scalar(
            select(DemoAccessRequest.id).where(
                DemoAccessRequest.email == current.identity.email,
                DemoAccessRequest.status == "approved",
            ).limit(1)
        )
        if approved is None:
            raise HTTPException(status_code=403, detail="Approved demo access is required for this stateless preview.")
        return current
    return dependency


def resolve_import_limits(current: AuthenticatedUser, db: Session) -> dict:
    """Apply global technical safety limits, never commercial plan limits."""
    return {
        "access_type": "authenticated",
        "max_records": settings.import_max_records,
        "max_upload_bytes": settings.import_max_upload_bytes,
    }

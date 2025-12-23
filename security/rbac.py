"""
Role-based access control (RBAC)
"""
from fastapi import Depends, HTTPException, status
from models.user import User, UserRole
from security.jwt import get_current_user


def require_role(*roles: UserRole):
    """Dependency to require specific role(s)"""
    async def check_role(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        return current_user
    return check_role


def is_admin(current_user: User = Depends(get_current_user)) -> User:
    """Check if user is admin"""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user


def is_merchant(current_user: User = Depends(get_current_user)) -> User:
    """Check if user is merchant or admin"""
    if current_user.role not in [UserRole.MERCHANT, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Merchant access required"
        )
    return current_user

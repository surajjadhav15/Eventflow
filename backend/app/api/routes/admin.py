
from fastapi import APIRouter, Depends

from app.api.deps import get_admin_user
from app.models.user import User


router = APIRouter(
    prefix="/api/v1/admin",
    tags=["Administration"],
)


@router.get("/test")
def admin_test(
    current_admin: User = Depends(get_admin_user),
):
    return {
        "message": "Admin access granted",
        "email": current_admin.email,
    }

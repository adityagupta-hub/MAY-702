from .auth import router as auth_router
from .users import router as users_router
from .trains import router as trains_router
from .bookings import router as bookings_router
from .payments import router as payments_router
from .coupons import router as coupons_router
from .pnr import router as pnr_router

__all__ = [
    "auth_router",
    "users_router",
    "trains_router",
    "bookings_router",
    "payments_router",
    "coupons_router",
    "pnr_router"
]

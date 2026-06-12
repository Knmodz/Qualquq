from .start import router as start_router
from .cards import router as cards_router
from .account import router as account_router
from .purchase import router as purchase_router
from .support import router as support_router
from .admin import router as admin_router

routers = [
    start_router,
    cards_router,
    account_router,
    purchase_router,
    support_router,
    admin_router,
]

__all__ = ["routers"]
from app.api.routes.auth import router as auth_router
from app.api.routes.users import router as users_router
from app.api.routes.dashboard import router as dashboard_router
from app.api.routes.leads import router as leads_router
from app.api.routes.appointments import router as appointments_router
from app.api.routes.quotes import router as quotes_router
from app.api.routes.contracts import router as contracts_router
from app.api.routes.followups import router as followups_router
from app.api.routes.segments import router as segments_router
from app.api.routes.targets import router as targets_router
from app.api.routes.logs import router as logs_router


all_routers = [
    auth_router,
    users_router,
    dashboard_router,
    leads_router,
    appointments_router,
    quotes_router,
    contracts_router,
    followups_router,
    segments_router,
    targets_router,
    logs_router,
]

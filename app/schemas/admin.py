from pydantic import BaseModel


class AdminStatsResponse(BaseModel):
    total_users: int
    total_bookings: int
    total_revenue: float
    active_trains: int
    pending_payments: int
    today_bookings: int
    month_revenue: float


class AdminReportRequest(BaseModel):
    report_type: str  # bookings, revenue, users, trains
    start_date: str
    end_date: str
    format: str = "json"  # json, csv, excel


class AdminReportResponse(BaseModel):
    report_id: str
    status: str
    data: dict

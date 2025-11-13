from fastapi import APIRouter
from src.pl.endpoints import schedule_endpoint, group_endpoint, teacher_endpoint, discipline_endpoint, auditorium_endpoint, auth_endpoint

api_router = APIRouter()
api_router.include_router(auth_endpoint.router)
api_router.include_router(schedule_endpoint.router)
api_router.include_router(group_endpoint.router)
api_router.include_router(teacher_endpoint.router)
api_router.include_router(discipline_endpoint.router)
api_router.include_router(auditorium_endpoint.router)

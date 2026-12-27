# Celery app: Redis carries the jobs
from celery import Celery

from ticketpilot.core.config import settings

celery_app = Celery("ticketpilot", broker=settings.redis_url, include=["ticketpilot.tasks"])
import logging
from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from apps.core.models import Log

logger = logging.getLogger(__name__)


@shared_task()
def clean_logs():
    logger.info("Started deleting old logs")

    thirty_days_ago = timezone.now() - timedelta(days=30)
    logs = Log.objects.filter(created_at__lte=thirty_days_ago)
    length_logs = len(logs)

    if logs:
        logs.delete()

    logger.info(f"Deleted {length_logs} logs")

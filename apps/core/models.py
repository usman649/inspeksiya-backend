from apps.abstraction.base_model import CreatedUpdatedAbstractModel
from django.db import models


class Event(CreatedUpdatedAbstractModel):
    title = models.CharField(max_length=255)
    date = models.DateField()
    start_time = models.TimeField(null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    owner = models.ForeignKey(
        "authentication.User", related_name="events", on_delete=models.CASCADE
    )
    participants = models.ManyToManyField(
        "authentication.User", related_name="event_participants", blank=True
    )

    def __str__(self):
        return self.title

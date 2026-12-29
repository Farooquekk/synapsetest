import secrets
import string

from django.db import models


MOODS = ["Sage", "Coral", "Amber", "Lilac", "Sky", "Rose", "Mint", "Plum"]
ANIMALS = ["Otter", "Falcon", "Panda", "Fox", "Koala", "Heron", "Lynx", "Turtle"]


def make_nickname():
    """A random name such as 'Lilac Otter', so nobody has to type a real one."""
    return f"{secrets.choice(MOODS)} {secrets.choice(ANIMALS)}"


def make_session_code():
    """Return a short random code such as 'k3v9q2xa'."""
    alphabet = string.ascii_lowercase + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(8))


class Circle(models.Model):
    """A small private leaderboard that friends join with a link."""

    code = models.CharField(max_length=8, unique=True, default=make_session_code, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.code


class TestSession(models.Model):
    session_code = models.CharField(
        max_length=8, unique=True, default=make_session_code, editable=False
    )
    created_at = models.DateTimeField(auto_now_add=True)
    baseline_avg_ms = models.FloatField(null=True, blank=True)
    congruent_avg_ms = models.FloatField(null=True, blank=True)
    incongruent_avg_ms = models.FloatField(null=True, blank=True)
    stroop_interference_ms = models.FloatField(null=True, blank=True)
    accuracy_percent = models.FloatField(null=True, blank=True)
    is_synthetic_qa_run = models.BooleanField(default=False)
    nickname = models.CharField(max_length=30, default=make_nickname)
    mode = models.CharField(max_length=5, choices=[("quick", "Quick"), ("full", "Full")], default="quick")
    circle = models.ForeignKey(
        Circle, null=True, blank=True, on_delete=models.SET_NULL, related_name="sessions"
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.session_code

    def score_parts(self):
        """The Focus Score is a game score out of 100. It is not a scientific measure."""
        accuracy = round((self.accuracy_percent or 0) / 2)
        speed = control = 0
        if self.congruent_avg_ms is not None and self.incongruent_avg_ms is not None:
            average = (self.congruent_avg_ms + self.incongruent_avg_ms) / 2
            # Full speed points at 500 ms or faster, none at 1500 ms or slower.
            speed = round(30 * min(max((1500 - average) / 1000, 0), 1))
            # Full control points with no slowdown, none at 400 ms or more.
            control = round(20 * min(max(1 - self.stroop_interference_ms / 400, 0), 1))
        return [("Accuracy", accuracy, 50), ("Speed", speed, 30), ("Focus control", control, 20)]

    @property
    def focus_score(self):
        return sum(points for _, points, _ in self.score_parts())

    def badges(self):
        earned = []
        if self.accuracy_percent == 100:
            earned.append(("Sharp Eye", "Every color answer was right."))
        if self.stroop_interference_ms is not None and self.stroop_interference_ms < 100 and self.accuracy_percent >= 90:
            earned.append(("Cool Head", "Less than 100 ms of slowdown with high accuracy."))
        if self.baseline_avg_ms is not None and self.baseline_avg_ms < 300:
            earned.append(("Quick Hands", "Baseline reaction under 300 ms."))
        return earned


class Trial(models.Model):
    TRIAL_TYPES = [
        ("baseline", "Baseline"),
        ("congruent", "Congruent"),
        ("incongruent", "Incongruent"),
    ]

    session = models.ForeignKey(TestSession, on_delete=models.CASCADE, related_name="trials")
    trial_type = models.CharField(max_length=12, choices=TRIAL_TYPES)
    # Baseline trials have no word or ink color, so these can be empty.
    word_shown = models.CharField(max_length=10, blank=True)
    ink_color = models.CharField(max_length=10, blank=True)
    user_choice = models.CharField(max_length=10)
    is_correct = models.BooleanField()
    reaction_time_ms = models.FloatField()

    class Meta:
        ordering = ["id"]

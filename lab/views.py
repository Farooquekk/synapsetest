import csv
import json
import math
import statistics

from django.db import transaction
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from .models import Circle, TestSession, Trial

COLORS = {"RED", "BLUE", "GREEN", "YELLOW"}
MODES = {
    "quick": {"baseline": 3, "congruent": 5, "incongruent": 5},
    "full": {"baseline": 3, "congruent": 12, "incongruent": 12},
}
MAX_REACTION_MS = 60000


def mean(values):
    """Average rounded to one decimal place, or None for an empty list."""
    return round(sum(values) / len(values), 1) if values else None


def clean_trial(raw):
    """Check one trial from the browser. Raise ValueError if it makes no sense."""
    if not isinstance(raw, dict):
        raise ValueError("Each trial must be an object.")

    trial_type = raw.get("trial_type")
    if trial_type not in MODES["quick"]:
        raise ValueError("Unknown trial type.")

    reaction = raw.get("reaction_time_ms")
    if isinstance(reaction, bool) or not isinstance(reaction, (int, float)):
        raise ValueError("Reaction time must be a number.")
    if not 0 < reaction <= MAX_REACTION_MS or not math.isfinite(reaction):
        raise ValueError("Reaction time is out of range.")

    if trial_type == "baseline":
        return {
            "trial_type": trial_type,
            "word_shown": "",
            "ink_color": "",
            "user_choice": "PRESS",
            "is_correct": True,
            "reaction_time_ms": float(reaction),
        }

    word = raw.get("word_shown")
    ink = raw.get("ink_color")
    choice = raw.get("user_choice")
    if not all(isinstance(v, str) and v in COLORS for v in (word, ink, choice)):
        raise ValueError("Unknown color.")
    if (word == ink) != (trial_type == "congruent"):
        raise ValueError("Trial type does not match the word and ink color.")

    return {
        "trial_type": trial_type,
        "word_shown": word,
        "ink_color": ink,
        "user_choice": choice,
        # The server decides what is correct. We never trust the browser for this.
        "is_correct": choice == ink,
        "reaction_time_ms": float(reaction),
    }


def summarise(trials):
    """Turn cleaned trials into the numbers shown on the results page."""

    def correct_times(kind):
        # Wrong answers are left out of the averages. This is common in Stroop studies.
        return [t["reaction_time_ms"] for t in trials if t["trial_type"] == kind and t["is_correct"]]

    congruent = mean(correct_times("congruent"))
    incongruent = mean(correct_times("incongruent"))
    interference = None
    if congruent is not None and incongruent is not None:
        interference = round(incongruent - congruent, 1)

    stroop = [t for t in trials if t["trial_type"] != "baseline"]
    accuracy = round(100 * sum(t["is_correct"] for t in stroop) / len(stroop), 1)

    return {
        "baseline_avg_ms": mean(correct_times("baseline")),
        "congruent_avg_ms": congruent,
        "incongruent_avg_ms": incongruent,
        "stroop_interference_ms": interference,
        "accuracy_percent": accuracy,
    }


def home(request):
    return render(request, "lab/home.html")


@ensure_csrf_cookie
def experiment(request):
    circle = Circle.objects.filter(code=request.GET.get("circle", "")).first()
    return render(request, "lab/experiment.html", {"circle": circle})


def ranked(circle):
    """Members of a circle, best Focus Score first."""
    return sorted(circle.sessions.all(), key=lambda s: (-s.focus_score, s.created_at))


@require_POST
def challenge(request, session_code):
    """Create a friend circle for this result, or open the one it already has."""
    with transaction.atomic():
        session = get_object_or_404(TestSession.objects.select_for_update(), session_code=session_code)
        if session.circle is None:
            session.circle = Circle.objects.create()
            session.save(update_fields=["circle"])
    return redirect("circle", session.circle.code)


def circle_board(request, code):
    circle = get_object_or_404(Circle, code=code)
    return render(request, "lab/circle.html", {"circle": circle, "members": ranked(circle)})


@require_POST
def save_session(request):
    try:
        payload = json.loads(request.body)
        if not isinstance(payload, dict) or not isinstance(payload.get("trials"), list):
            raise ValueError("Send a list of trials.")
        mode = payload.get("mode", "quick")
        if not isinstance(mode, str) or mode not in MODES:
            raise ValueError("Unknown mode.")
        counts = MODES[mode]
        if len(payload["trials"]) != sum(counts.values()):
            raise ValueError(f"A {mode} session needs {sum(counts.values())} trials.")

        trials = [clean_trial(raw) for raw in payload["trials"]]
        for kind, expected in counts.items():
            if sum(t["trial_type"] == kind for t in trials) != expected:
                raise ValueError(f"A session needs {expected} {kind} trials.")
    except (ValueError, UnicodeDecodeError) as error:
        return JsonResponse({"error": str(error)}, status=400)

    circle = None
    if payload.get("circle"):
        circle = Circle.objects.filter(code=str(payload["circle"])).first()

    with transaction.atomic():
        session = TestSession.objects.create(
            is_synthetic_qa_run=payload.get("is_synthetic") is True,
            mode=mode,
            circle=circle,
            **summarise(trials),
        )
        Trial.objects.bulk_create([Trial(session=session, **t) for t in trials])

    return JsonResponse(
        {
            "session_code": session.session_code,
            "results_url": reverse("results", args=[session.session_code]),
        },
        status=201,
    )


def spread(trials):
    """Median and spread of the correct answers in each group."""
    rows = []
    for kind, label in Trial.TRIAL_TYPES:
        times = [t.reaction_time_ms for t in trials if t.trial_type == kind and t.is_correct]
        rows.append(
            {
                "label": label,
                "count": len(times),
                "median": statistics.median(times) if times else None,
                "fastest": min(times) if times else None,
                "slowest": max(times) if times else None,
                # Standard deviation needs at least two values.
                "sd": statistics.stdev(times) if len(times) > 1 else None,
            }
        )
    return rows


def interpret(score):
    if score is None:
        return (
            "There were no correct answers in one of the two Stroop groups, "
            "so a score could not be worked out. Try again and go a little slower."
        )
    if score > 0:
        return (
            f"You were {score:.0f} ms slower when the word and the ink disagreed. "
            "This is the Stroop effect. Reading happens almost on its own, "
            "so your brain needed extra time to hold back the word and name the ink."
        )
    return (
        "You were not slower on the mismatched words this time. "
        "That can happen in a short test with only five trials of each kind. "
        "Luck, practice and guessing can all hide the effect."
    )


def results(request, session_code):
    session = get_object_or_404(TestSession, session_code=session_code)
    trials = list(session.trials.all())
    rank = None
    if session.circle:
        members = ranked(session.circle)
        rank = {"place": members.index(session) + 1, "total": len(members)}
    chart_data = {
        "congruent": session.congruent_avg_ms,
        "incongruent": session.incongruent_avg_ms,
        "accuracy": session.accuracy_percent,
        "trials": [
            {"type": t.trial_type, "ms": round(t.reaction_time_ms, 1), "correct": t.is_correct}
            for t in trials
        ],
    }
    return render(
        request,
        "lab/results.html",
        {
            "session": session,
            "rank": rank,
            "trials": trials,
            "spread": spread(trials),
            "chart_data": chart_data,
            "interpretation": interpret(session.stroop_interference_ms),
        },
    )


def trials_csv(request, session_code):
    """Download the raw trials of one session for your own analysis."""
    session = get_object_or_404(TestSession, session_code=session_code)
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = f'attachment; filename="synapsetest-{session.session_code}.csv"'
    writer = csv.writer(response)
    writer.writerow(["trial", "type", "word", "ink", "choice", "correct", "reaction_time_ms"])
    for number, t in enumerate(session.trials.all(), start=1):
        writer.writerow(
            [number, t.trial_type, t.word_shown, t.ink_color, t.user_choice,
             t.is_correct, round(t.reaction_time_ms, 1)]
        )
    return response


def qa_lab(request):
    sessions = list(TestSession.objects.all()[:20])
    chart_data = [
        {
            "code": s.session_code,
            "score": s.stroop_interference_ms,
            "synthetic": s.is_synthetic_qa_run,
        }
        for s in reversed(sessions)
        if s.stroop_interference_ms is not None
    ]
    return render(request, "lab/qa_lab.html", {"sessions": sessions, "chart_data": chart_data})

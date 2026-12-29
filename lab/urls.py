from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("experiment/", views.experiment, name="experiment"),
    path("api/sessions/save/", views.save_session, name="save_session"),
    path("results/<slug:session_code>/", views.results, name="results"),
    path("results/<slug:session_code>/trials.csv", views.trials_csv, name="trials_csv"),
    path("results/<slug:session_code>/challenge/", views.challenge, name="challenge"),
    path("circle/<slug:code>/", views.circle_board, name="circle"),
    path("qa-lab/", views.qa_lab, name="qa_lab"),
]

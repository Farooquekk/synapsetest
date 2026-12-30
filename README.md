<div align="center">

# **SynapseTest**

![Hackathon](https://img.shields.io/badge/Hackathon-NeuroQuest%202026-E87722?style=flat-square)
![Focus](https://img.shields.io/badge/Focus-Cognitive%20Neuroscience%20%26%20QA-7FA99B?style=flat-square)
![Stack](https://img.shields.io/badge/Stack-Django%20%7C%20Playwright%20%7C%20SQLite-7B8CDE?style=flat-square)

**A browser-based cognitive neuroscience lab with automated QA timing verification**

[Overview](#overview) • [Features](#features) • [Methodology](#methodology) • [Scoring](#scoring-and-formulas) • [Architecture](#project-architecture) • [Quick Start](#quick-start) • [Screenshots](#screenshots) • [Roadmap](#roadmap) • [References](#references)

</div>

---

## Overview

**SynapseTest** is a web application built for **NeuroQuest 2026** that measures baseline reaction time and the **Stroop interference effect**. Players complete a short baseline task, an optional practice round, and a **Quick** (10 trials) or **Full** (24 trials) Stroop color task, then review averages, steadiness stats, three charts, a Focus Score, badges, CSV exports, and friend leaderboards.

Because my background is QA automation, the main engineering hook is a **Synthetic Human Subject** in Playwright. Instead of assuming browser timing and scoring math are right, an automated test runs the experiment with controlled pauses (**250 ms** for matching trials and **650 ms** for mismatched trials) and verifies that the server calculations and results page match.

### Color Palette

| Role | Hex | Swatch |
| :--- | :--- | :--- |
| Cream canvas | `#FAF7F2` | ![#FAF7F2](https://img.shields.io/badge/-FAF7F2-FAF7F2?style=flat-square) |
| Sage (baseline / congruent) | `#7FA99B` | ![#7FA99B](https://img.shields.io/badge/-7FA99B-7FA99B?style=flat-square) |
| Coral (primary actions) | `#D9826C` | ![#D9826C](https://img.shields.io/badge/-D9826C-D9826C?style=flat-square) |
| Periwinkle (incongruent) | `#7B8CDE` | ![#7B8CDE](https://img.shields.io/badge/-7B8CDE-7B8CDE?style=flat-square) |
| Butterscotch (alerts) | `#E6B873` | ![#E6B873](https://img.shields.io/badge/-E6B873-E6B873?style=flat-square) |

## The Problem

Human reading is fast and largely automatic. When a color word is printed in a conflicting ink color (for example, the word **RED** in blue ink), automatic word recognition competes with conscious ink naming. This slowdown is the Stroop effect.

Measuring that slowdown in a browser has a catch: interference is often measured in tens or hundreds of milliseconds. A bug in event timing, serialization, rounding, or server aggregation can produce believable numbers that are scientifically wrong.

## Features

| Area | What you get |
| :--- | :--- |
| Experiment | Baseline task, optional practice, Quick and Full modes, keyboard and touch input |
| Feedback | Correct or wrong after each color answer, with time in milliseconds |
| Results | Averages, accuracy, Stroop interference, three charts and every raw trial |
| Analysis | Median, fastest, slowest and standard deviation, plus CSV download |
| Friends | Shareable leaderboard with random nicknames |
| QA Lab | Human runs and synthetic runs shown separately |
| Design | Light and dark pastel themes, reduced motion support |

## Research Questions

1. How fast does a participant respond to a simple visual onset signal (baseline reaction time)?
2. How much slower is color naming when word meaning and ink color conflict compared to when they match?
3. What is the participant's response accuracy across the session?
4. Can the application prove that its timing capture, scoring rules, and interference math stay accurate across repeatable runs?

## Methodology

1. **Landing and theme setup:** Users view the Stroop explanation, neuron animation, pathway visuals, and light or dark pastel themes.
2. **Mode selection:** Choose **Quick** (10 color trials) or **Full** (24 color trials).
3. **Baseline phase:** 3 trials. Press `Space` or tap when the circle turns green.
4. **Practice phase (optional):** 4 unscored trials to learn the controls.
5. **Stroop color task:** Name the ink color with on-screen buttons or the `R`, `B`, `G`, and `Y` keys. The stimulus stays on a consistent paper surface so theme switching does not change ink contrast, and animations do not delay stimulus onset.
6. **Server-side scoring:** The browser collects trial timings and sends the batch to Django. Only **correct** answers count toward averages, and Django computes:
   - `Stroop Interference Score (ms) = Mean Incongruent RT - Mean Congruent RT`
   - Example: `780 ms - 620 ms = 160 ms`
7. **Results, friends, and QA Lab:** View averages, steadiness stats, three charts, raw trial rows, CSV export, Focus Score (accuracy 50, speed 30, small Stroop slowdown 20), badges, friend challenge links with random nicknames, and the QA Lab view separating synthetic runs from human sessions.

## Scoring and Formulas

```text
Interference (ms) = Mean Incongruent RT - Mean Congruent RT
Accuracy (%)      = Correct color answers / Color trials x 100
Focus Score       = Accuracy (max 50) + Speed (max 30) + Control (max 20)
```

| Part | Full points | Zero points |
| :--- | :--- | :--- |
| Accuracy (50) | 100% correct | 0% correct |
| Speed (30) | Color average of 500 ms or faster | 1500 ms or slower |
| Control (20) | No slowdown on mismatched words | 400 ms slowdown or more |

| Badge | How to earn it |
| :--- | :--- |
| Sharp Eye | 100% accuracy |
| Cool Head | Slowdown under 100 ms with at least 90% accuracy |
| Quick Hands | Baseline average under 300 ms |

The Focus Score and badges are for fun. They are not scientific measures.

## Routes

| Route | Purpose |
| :--- | :--- |
| `/` | Landing page |
| `/experiment/` | Test runner |
| `/api/sessions/save/` | Saves a finished session (POST) |
| `/results/<session_code>/` | Results dashboard |
| `/results/<session_code>/trials.csv` | Raw trial download |
| `/circle/<code>/` | Friend leaderboard |
| `/qa-lab/` | QA verification page |

## Tech Stack and Tools

| Layer | Tools | Notes |
| :--- | :--- | :--- |
| Backend | ![Django](https://img.shields.io/badge/Django-092E20?style=flat-square&logo=django&logoColor=white) | Models, views, server scoring, Django templates |
| Database | ![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white) | Local storage for sessions, trials, and friend circles |
| Frontend | ![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=flat-square&logo=html5&logoColor=white) ![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=flat-square&logo=css3&logoColor=white) ![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square&logo=javascript&logoColor=black) | Pastel light and dark themes, keyboard and touch input |
| Charts & Motion | **Chart.js** (MIT), **GSAP**, **canvas-confetti** (ISC) | Bundled under `lab/static` for offline demos |
| Fonts | **Bricolage Grotesque**, **Manrope**, **DM Mono** | Bundled locally (OFL) |
| QA Automation | ![Playwright](https://img.shields.io/badge/Playwright-2EAD33?style=flat-square&logo=playwright&logoColor=white) **Chromium** | Synthetic Human Subject and friend-circle join checks |
| Workflow | ![Git](https://img.shields.io/badge/Git-F05032?style=flat-square&logo=git&logoColor=white) ![GitHub](https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white) ![VS Code](https://img.shields.io/badge/VS%20Code-007ACC?style=flat-square&logo=visual-studio-code&logoColor=white) **Claude, Gemini, GPT** | Version control, editing, and help from AI assistants with code and testing |

## Project Architecture

```text
synapsetest/
├── manage.py
├── requirements.txt
├── synapsetest/              # Django project settings and root URLs
├── lab/
│   ├── models.py             # Sessions, trials, friend circles, nicknames
│   ├── views.py              # Test flow, server scoring, CSV export, QA Lab
│   ├── urls.py
│   ├── templates/lab/        # Home, experiment, results, QA Lab templates
│   └── static/               # Logo, local Chart.js, GSAP, confetti and fonts
└── tests/
    └── verify_synapsetest.py # Playwright synthetic runner and assertions
```

## Quick Start

Requires Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m playwright install chromium
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000`.

### Verify the Timer (Playwright)

With the Django server running, open a second terminal in the same virtual environment:

```bash
python tests/verify_synapsetest.py
```

The script waits **250 ms** on matching trials and **650 ms** on mismatched trials, creates a friend circle, has a second synthetic runner join, and checks:

- Accuracy is 100%
- Interference score is above 250 ms (a recent run measured about 401.5 ms)
- Each average stays within 100 ms of its target pause
- The results page loads and the chart is visible

To watch the robot take the test in a real window:

```bash
HEADED=1 python tests/verify_synapsetest.py
# Windows PowerShell: $env:HEADED=1; python tests/verify_synapsetest.py
```

## Screenshots

| Light Landing | Dark Landing | Landing Pathways |
| :---: | :---: | :---: |
| ![Light Landing](z_ss_folder/01_landing_page.png) | ![Dark Landing](z_ss_folder/01_dark_mode_landing_page.png) | ![Landing Pathways](z_ss_folder/02_landing_page_con.png) |

| Experiment Setup | Baseline Onset | Stroop Color Task |
| :---: | :---: | :---: |
| ![Experiment Setup](z_ss_folder/03_experiment_ini.png) | ![Baseline Onset](z_ss_folder/04_experiment_baseline.png) | ![Stroop Color Task](z_ss_folder/05_experiment_pick_the_col.png) |

| Results Summary | Results Chart | Trial Timeline |
| :---: | :---: | :---: |
| ![Results Summary](z_ss_folder/06_result.png) | ![Results Chart](z_ss_folder/07_result_graph_01.png) | ![Trial Timeline](z_ss_folder/08_result_trail_by_trial_graph.png) |

| Steadiness View | Trial Table | CSV in WPS |
| :---: | :---: | :---: |
| ![Steadiness View](z_ss_folder/09_how_stead_was_I.png) | ![Trial Table](z_ss_folder/10_trial_by_trial_result.png) | ![CSV in WPS](z_ss_folder/11_csv_download_result_in_wps.png) |

| Interference Across Sessions | Recent Human Sessions |
| :---: | :---: |
| ![Interference Across Sessions](z_ss_folder/12_interference_across_different_sessions_graph.png) | ![Recent Human Sessions](z_ss_folder/13_recent_session_results_human.png) |

## Limitations and Privacy

- **Not a medical or diagnostic tool:** Short trial counts (10 or 24 color trials) are for educational exploration, not clinical assessment.
- **Hardware and timing scope:** Playwright verifies software timing and server math, not monitor refresh lag or keyboard switch latency.
- **Focus Score and badges:** Game-like summaries for engagement, not peer-reviewed psychometric scales.
- **Anti-cheat and synthetic tags:** Client-side reaction times can be spoofed by a determined user, and synthetic run labels rely on browser reporting rather than cryptographic proof.
- **Privacy:** No names, emails, or account credentials are collected; friend leaderboards use random nicknames. Anyone with a result link or access to QA Lab can view that session. Friend links work across devices once deployed online.

## Roadmap

- Host a public live demo
- Add more trials and neutral words for a stronger measurement
- Split leaderboards by Quick and Full mode
- Stop the Focus Score from rewarding deliberately slow matching answers
- Add progress tracking and other tasks such as Flanker, Go/No-Go and N-back
- Add Urdu and Sindhi

## References

### Neuroscience & Cognitive Psychology
- Stroop, J. R. (1935). Studies of interference in serial verbal reactions. *Journal of Experimental Psychology*, 18, 643-662. https://doi.org/10.1037/h0054651
- MacLeod, C. M. (1991). Half a century of research on the Stroop effect: An integrative review. *Psychological Bulletin*, 109(2), 163-203. https://doi.org/10.1037/0033-2909.109.2.163
- Posner, M. I., & Snyder, C. R. R. (1975). Attention and cognitive control. In R. L. Solso (Ed.), *Information Processing and Cognition: The Loyola Symposium*.

### Web Timing & QA Automation
- MDN Web Docs: `performance.now()` and High Resolution Time API. https://developer.mozilla.org/en-US/docs/Web/API/Performance/now
- W3C High Resolution Time specification. https://www.w3.org/TR/hr-time-3/
- Playwright for Python documentation. https://playwright.dev/python/

### Frameworks, Libraries & Fonts
- Django documentation. https://docs.djangoproject.com/
- Chart.js documentation (MIT). https://www.chartjs.org/
- GSAP documentation. https://gsap.com/docs/
- canvas-confetti repository (ISC). https://github.com/catdad/canvas-confetti
- Google Fonts: Bricolage Grotesque, Manrope, and DM Mono (OFL). https://fonts.google.com/

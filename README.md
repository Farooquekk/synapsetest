<div align="center">

# **SynapseTest**

**A browser-based cognitive neuroscience lab with automated QA timing verification**

Built for **NeuroQuest 2026**

[Overview](#overview) • [Methodology](#methodology) • [Architecture](#architecture) • [Quick Start](#quick-start) • [Screenshots](#screenshots) • [References](#references)

</div>

---

## Overview

**SynapseTest** is a web application for measuring baseline reaction time and the Stroop interference effect in the browser. Users complete a short baseline task, an optional practice round, and a **Quick** (10 trials) or **Full** (24 trials) Stroop color test, then view summary statistics, charts, a **Focus Score**, badges, CSV exports, and friend leaderboards.

My background is QA automation, so the core engineering hook is a **Synthetic Human Subject** in **Playwright**. Instead of assuming browser timing and scoring math are right, an automated script runs the test with controlled pauses (250 ms for matching trials and 650 ms for mismatched trials) and verifies that the server calculations and results page match expectations.

## The Problem

Human reading is fast and largely automatic. When a color word is printed in a conflicting ink color (such as **RED** in blue ink), automatic word recognition competes with conscious ink naming. This slowdown is the Stroop effect.

Measuring that slowdown on the web introduces a second problem: interference is often measured in tens or hundreds of milliseconds. A small bug in event timing, payload serialization, rounding, or server aggregation can produce plausible-looking numbers that are scientifically wrong.

## Research Questions

1. How fast does a participant respond to a simple visual onset signal (baseline reaction time)?
2. How much slower is color naming when word meaning and ink color conflict compared to when they match?
3. What is the participant's response accuracy across the session?
4. Can the application prove that its timing capture, scoring rules, and interference math stay accurate under repeatable runs?

## Methodology and How It Works

1. **Home page:** Introduces the Stroop effect with an animated neuron network, sample color words, pathway visuals, and light or dark pastel themes.
2. **Mode selection:** Choose **Quick** (10 color trials) or **Full** (24 color trials).
3. **Baseline phase:** 3 trials. Press `Space` or tap when the stimulus circle turns green.
4. **Practice phase (optional):** 4 unscored trials to get comfortable with the controls.
5. **Stroop color task:** Name the ink color using on-screen buttons or the `R`, `B`, `G`, and `Y` keys. The stimulus sits on a consistent paper surface so theme switching does not alter ink contrast, and animations do not delay stimulus onset.
6. **Server-side scoring:** The browser records trial timings and sends the batch to **Django**. Only **correct** answers count toward averages, and the server computes summary metrics:
   - `Stroop Interference Score (ms) = Mean Incongruent RT - Mean Congruent RT`
   - Example: `780 ms - 620 ms = 160 ms`
7. **Results and QA Lab:** View averages, steadiness stats, three charts, raw trial rows, CSV download, **Focus Score** (accuracy 50, speed 30, low Stroop slowdown 20), badges, friend challenge links with random nicknames, and the **QA Lab** page separating synthetic **Playwright** runs from human sessions.

## Visual Palette

The interface uses soft pastel accents and warm neutrals with a consistent paper surface behind stimuli:

- **Light Canvas:** `#FAF7F2` (Warm Cream)
- **Dark Canvas:** Pastel dark surface with a fixed paper stimulus panel
- **Primary Ink:** `#2C2926` (Espresso Charcoal)
- **Baseline / Congruent Accent:** `#7FA99B` (Sage Green)
- **Primary Action Accent:** `#D9826C` (Terracotta Coral)
- **Incongruent Accent:** `#7B8CDE` (Dusty Periwinkle)
- **Alert / Timing Accent:** `#E6B873` (Soft Butterscotch)

## Tech Stack and Tools

| Layer | Tool / Library | Notes |
| :--- | :--- | :--- |
| Backend | ![Django](https://img.shields.io/badge/Django-092E20?style=flat&logo=django&logoColor=white) **Django** | Models, views, server scoring, templates |
| Database | ![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat&logo=sqlite&logoColor=white) **SQLite** | Local persistence for sessions, trials, and leaderboards |
| Frontend | ![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=flat&logo=html5&logoColor=white) ![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=flat&logo=css3&logoColor=white) ![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat&logo=javascript&logoColor=black) **HTML5 / CSS3 / JS** | Templates, pastel light and dark themes |
| Charts and Motion | **Chart.js** (MIT), **GSAP**, **canvas-confetti** (ISC) | Bundled locally under `lab/static` for offline demos |
| Typography | **Bricolage Grotesque**, **Manrope**, **DM Mono** | Bundled locally (OFL) |
| QA Automation | ![Playwright](https://img.shields.io/badge/Playwright-2EAD33?style=flat&logo=playwright&logoColor=white) **Playwright** (Chromium) | Synthetic Human Subject and friend-circle join checks |
| Workflow | ![Git](https://img.shields.io/badge/Git-F05032?style=flat&logo=git&logoColor=white) ![GitHub](https://img.shields.io/badge/GitHub-181717?style=flat&logo=github&logoColor=white) ![VS Code](https://img.shields.io/badge/VS%20Code-007ACC?style=flat&logo=visual-studio-code&logoColor=white) **Claude** | Editor, version control, and AI coding assistance |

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
│   └── static/               # Local Chart.js, GSAP, confetti, fonts, CSS/JS
├── tests/
│   └── verify_synapsetest.py # Playwright synthetic runner and assertions
└── z_ss_folder/              # Captured UI, chart, CSV, and QA Lab screenshots
```

## Quick Start

Requires **Python 3.10** or newer.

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

The script waits 250 ms on matching trials and 650 ms on mismatched trials, creates a friend circle, has a second synthetic runner join, and checks that:

- Accuracy is 100%
- Interference score is above 250 ms (a recent run measured about 401.5 ms)
- Each average stays within 100 ms of its target pause
- The results page loads and the chart is visible

## Screenshots

| Home (Light) | Home (Dark) | Home (Lower View) |
| :---: | :---: | :---: |
| ![Home Light](z_ss_folder/01_landing_page.png) | ![Home Dark](z_ss_folder/01_dark_mode_landing_page.png) | ![Home Lower](z_ss_folder/02_landing_page_con.png) |

| Experiment Setup | Baseline Signal | Stroop Color Choice |
| :---: | :---: | :---: |
| ![Experiment Setup](z_ss_folder/03_experiment_ini.png) | ![Baseline Signal](z_ss_folder/04_experiment_baseline.png) | ![Stroop Choice](z_ss_folder/05_experiment_pick_the_col.png) |

| Results Overview | Summary Chart | Trial-by-Trial Chart |
| :---: | :---: | :---: |
| ![Results Overview](z_ss_folder/06_result.png) | ![Summary Chart](z_ss_folder/07_result_graph_01.png) | ![Trial Chart](z_ss_folder/08_result_trail_by_trial_graph.png) |

| Steadiness View | Raw Trial Table | CSV in WPS |
| :---: | :---: | :---: |
| ![Steadiness](z_ss_folder/09_how_stead_was_I.png) | ![Trial Table](z_ss_folder/10_trial_by_trial_result.png) | ![CSV Export](z_ss_folder/11_csv_download_result_in_wps.png) |

| Cross-Session Interference | Recent Human Sessions |
| :---: | :---: |
| ![Cross-Session](z_ss_folder/12_interference_across_different_sessions_graph.png) | ![Human Sessions](z_ss_folder/13_recent_session_results_human.png) |

## Limitations and Privacy

- **Not a medical or diagnostic tool:** Short trial counts (such as 10 or 24 color trials) are for educational exploration, not clinical assessment.
- **Hardware and timing scope:** **Playwright** verifies software timing and server math, not monitor refresh lag or keyboard switch latency.
- **Focus Score and badges:** Game-like summaries for engagement, not peer-reviewed psychometric scales.
- **Anti-cheat and synthetic tags:** Client-side reaction times can be spoofed by a determined user, and synthetic run labels rely on browser reporting rather than cryptographic proof.
- **Privacy:** No names, emails, or account credentials are collected; friend leaderboards use random nicknames. Anyone with a result link or access to **QA Lab** can view that session. Friend links work across devices once deployed online.

## References

### Scientific Literature

- Stroop, J. R. (1935). Studies of interference in serial verbal reactions. *Journal of Experimental Psychology*, 18, 643-662. https://doi.org/10.1037/h0054651
- MacLeod, C. M. (1991). Half a century of research on the Stroop effect: An integrative review. *Psychological Bulletin*, 109(2), 163-203. https://doi.org/10.1037/0033-2909.109.2.163
- Posner, M. I., and Snyder, C. R. R. (1975). Attention and cognitive control. In R. L. Solso (Ed.), *Information Processing and Cognition: The Loyola Symposium* (pp. 55-85). Lawrence Erlbaum Associates.

### Web Timing and Testing Standards

- W3C. (2024). *High Resolution Time Level 3* (`performance.now()`). https://www.w3.org/TR/hr-time-3/
- MDN Web Docs. *Performance.now()*. https://developer.mozilla.org/en-US/docs/Web/API/Performance/now
- Microsoft. *Playwright for Python Documentation*. https://playwright.dev/python/

### Frameworks and Libraries

- Django Software Foundation. *Django Documentation*. https://docs.djangoproject.com/
- Chart.js Contributors. *Chart.js* (MIT License). https://www.chartjs.org/
- GreenSock. *GSAP Documentation*. https://gsap.com/docs/v3/
- Catdad. *canvas-confetti* (ISC License). https://github.com/catdad/canvas-confetti
- Google Fonts. *Bricolage Grotesque*, *Manrope*, and *DM Mono* (SIL Open Font License). https://fonts.google.com/
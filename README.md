# SynapseTest

A small brain lab in your browser. It measures how fast you react and how much a mismatched color word slows you down.

Built for NeuroQuest 2026.

## The idea

See the word RED printed in blue ink. Now name the ink. Most people slow down, because reading happens almost on its own and competes with naming the color. This is the Stroop effect.

My background is QA automation, so I did not want to just hope the timer worked. SynapseTest includes a Synthetic Human Subject: a Playwright script that takes the test with delays we choose, then checks that the numbers on screen match.

## How it works

1. Baseline: 3 trials. Press Space or tap when the circle turns green.
2. Stroop: 10 trials, 5 matching and 5 mismatched. Pick the ink color with the buttons or the R, B, G and Y keys.
3. Results: averages, accuracy, three charts, steadiness stats, every raw trial and a CSV download.

4. Friends: press Challenge a friend and share the link. Everyone gets a random nickname on one leaderboard.

You can pick Quick (10 color trials) or Full (24), and try 4 unscored practice words first.

The Focus Score (accuracy 50, speed 30, small Stroop slowdown 20) and the badges are for fun. They are not scientific measures. Reaction times come from the player's browser, so a determined person could cheat.

The site has light and dark pastel themes. The stimulus always sits on the same paper color, so ink colors never change between themes. Animations never delay the stimulus, and they turn off if your system asks for reduced motion.

Stroop Interference Score (ms) = Mean Incongruent Reaction Time minus Mean Congruent Reaction Time.

Only correct answers count toward the averages. The server scores each answer and computes every number.

## Run it

You need Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m playwright install chromium
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000

## Verify the timer

Keep the server running. In a second terminal, with the same virtual environment:

```bash
python tests/verify_synapsetest.py
```

The script pauses 250 ms on matching words and 650 ms on mismatched words. It also creates a friend circle and has a second robot join it. It passes only if accuracy is 100%, the interference score is above 250 ms, each average is within 100 ms of the chosen pause, the results page loads and the chart is visible.

Automated browsers are tagged as synthetic runs on the QA Lab page, so they are not mixed up with people.

## Built with

Django, SQLite, plain HTML, CSS, JavaScript and Playwright, plus:

* Chart.js (MIT) for charts
* GSAP (GreenSock standard license) for animation
* canvas-confetti (ISC) for the perfect score celebration
* Bricolage Grotesque, Manrope and DM Mono fonts (OFL)

The libraries and fonts are stored in `lab/static`, so the app works without internet once installed.

## Limits

This is an educational demo, not a medical test. Thirteen trials are too few to judge anyone's attention. Screens and keyboards add their own delay, and the Playwright test does not measure it. The synthetic tag relies on the browser reporting itself, so it is a label and not a security feature.

All sessions are anonymous. No names, emails or personal identifiers are collected. Anyone with a result link or access to the QA Lab page can see that session.

## References

Stroop, J. R. (1935). Studies of interference in serial verbal reactions. Journal of Experimental Psychology, 18, 643 to 662. https://doi.org/10.1037/h0054651

MacLeod, C. M. (1991). Half a century of research on the Stroop effect: An integrative review. Psychological Bulletin, 109(2), 163 to 203.

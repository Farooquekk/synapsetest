"""Synthetic Human Subject test for SynapseTest.

Start the server first:  python manage.py runserver
Then run:                python tests/verify_synapsetest.py
Watch it in a window:    HEADED=1 python tests/verify_synapsetest.py
"""

import os
import re

from playwright.sync_api import expect, sync_playwright

BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:8000")
BASELINE_DELAY_MS = 300
CONGRUENT_DELAY_MS = 250
INCONGRUENT_DELAY_MS = 650
# Extra time allowed for the robot itself to see the stimulus and press a key.
TOLERANCE_MS = 100

# The browser reports ink colors as rgb() text. These match the hex values in the page.
RGB_TO_COLOR = {
    "rgb(179, 56, 44)": "RED",
    "rgb(36, 86, 166)": "BLUE",
    "rgb(47, 122, 69)": "GREEN",
    "rgb(168, 123, 0)": "YELLOW",
}


def number(page, element_id):
    return float(page.locator(f"#{element_id}").get_attribute("data-value"))


def wait_for_stimulus(page):
    # Check on every animation frame. expect() retries with growing gaps,
    # which would add hundreds of random milliseconds to each reaction time.
    page.wait_for_function("document.querySelector('#stage').dataset.state === 'go'")


def run_baseline(page):
    page.get_by_role("button", name="Begin", exact=True).click()
    for trial in range(1, 4):
        expect(page.locator("#counter")).to_have_text(f"Baseline {trial} of 3")
        wait_for_stimulus(page)
        page.wait_for_timeout(BASELINE_DELAY_MS)
        page.keyboard.press("Space")


def run_stroop(page):
    page.get_by_role("button", name="Start color task").click()
    for trial in range(1, 11):
        expect(page.locator("#counter")).to_have_text(f"Stroop {trial} of 10")
        wait_for_stimulus(page)

        word = page.locator("#word").inner_text()
        rgb = page.locator("#word").evaluate("el => getComputedStyle(el).color")
        ink = RGB_TO_COLOR[rgb]

        delay = CONGRUENT_DELAY_MS if word == ink else INCONGRUENT_DELAY_MS
        page.wait_for_timeout(delay)
        page.keyboard.press(ink[0].lower())


def main():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=os.environ.get("HEADED") != "1")
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))

        response = page.goto(f"{BASE_URL}/experiment/")
        assert response.status == 200, "Experiment page did not load"

        results_responses = []
        page.on(
            "response",
            lambda r: results_responses.append(r) if "/results/" in r.url else None,
        )

        run_baseline(page)
        run_stroop(page)

        page.wait_for_url(re.compile(r"/results/[a-z0-9]{8}/$"))
        assert results_responses and results_responses[0].status == 200, "Results page failed"

        baseline = number(page, "baseline")
        congruent = number(page, "congruent")
        incongruent = number(page, "incongruent")
        interference = number(page, "interference")
        accuracy = number(page, "accuracy")

        assert accuracy == 100, f"Accuracy was {accuracy}"
        assert interference > 250, f"Interference was only {interference} ms"
        # Each average must be close to the pause we chose. A timer can never
        # report less than the pause, and should not report much more.
        for name, measured, delay in [
            ("Baseline", baseline, BASELINE_DELAY_MS),
            ("Congruent", congruent, CONGRUENT_DELAY_MS),
            ("Incongruent", incongruent, INCONGRUENT_DELAY_MS),
        ]:
            assert delay - 5 <= measured <= delay + TOLERANCE_MS, f"{name} was {measured} ms"
        assert abs(interference - (incongruent - congruent)) < 0.2, "Formula mismatch"
        expect(page.locator("#chart")).to_be_visible()
        # A canvas can be visible and still empty, so ask Chart.js what it drew.
        page.wait_for_function("window.Chart && Chart.getChart(document.getElementById('chart'))")
        bars = page.evaluate("Chart.getChart(document.getElementById('chart')).data.datasets[0].data")
        assert bars == [congruent, incongruent], f"Chart shows {bars}"
        # Friend flow: make a circle, then a second robot joins it in its own browser.
        page.get_by_role("button", name="Challenge a friend").click()
        page.wait_for_url(re.compile(r"/circle/[a-z0-9]{8}/$"))
        friend = browser.new_context().new_page()
        friend.on("pageerror", lambda error: errors.append(str(error)))
        friend.goto(page.url)
        friend.get_by_role("link", name="Take the test").click()
        run_baseline(friend)
        run_stroop(friend)
        friend.wait_for_url(re.compile(r"/results/[a-z0-9]{8}/$"))
        page.reload()
        expect(page.locator("#board tr")).to_have_count(2)

        assert not errors, f"JavaScript errors: {errors}"

        print("PASS")
        print(f"  Leaderboard  : {page.url}")
        print(f"  Baseline     : {baseline} ms")
        print(f"  Congruent    : {congruent} ms")
        print(f"  Incongruent  : {incongruent} ms")
        print(f"  Interference : {interference} ms")
        print(f"  Accuracy     : {accuracy}%")
        browser.close()


if __name__ == "__main__":
    main()

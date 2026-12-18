"""
Slot watcher: checks the VFS appointment page and sends a phone alert (ntfy)
when the "no slots available" message is gone. It does NOT book anything.

Env vars:
  START_URL   (required) the VFS page where you start scheduling
  NTFY_TOPIC  (required) your private ntfy topic name
  APPLICANTS  (optional) default "1"
  CATEGORY    (optional) default "MVV" (matched against the dropdown text)
  CATEGORY2   (optional) default "Study"

Exit codes: 0 = checked fine (slot or no slot), 2 = blocked / page not as expected.
"""
import os
import sys
import urllib.request

from playwright.sync_api import sync_playwright

START_URL = os.environ["START_URL"]
NTFY_TOPIC = os.environ["NTFY_TOPIC"]
APPLICANTS = os.environ.get("APPLICANTS", "1")
CAT_A = os.environ.get("CATEGORY", "MVV").lower()
CAT_B = os.environ.get("CATEGORY2", "Study").lower()

NO_SLOT_TEXT = "no slots available"
BLOCK_HINTS = ["access denied", "captcha", "verify you are human", "just a moment",
               "unusual traffic", "403 forbidden", "request blocked"]


def notify(title, message, priority="default"):
    req = urllib.request.Request(
        f"https://ntfy.sh/{NTFY_TOPIC}",
        data=message.encode("utf-8"),
        headers={"Title": title, "Priority": priority, "Tags": "bell"},
        method="POST",
    )
    urllib.request.urlopen(req, timeout=20).read()


def pick_category(page):
    """Select the dropdown option containing both CAT_A and CAT_B."""
    sel = page.locator("select").first
    options = sel.locator("option").all_text_contents()
    for text in options:
        low = text.lower()
        if CAT_A in low and CAT_B in low:
            sel.select_option(label=text)
            return True
    return False


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        page.goto(START_URL, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(2000)

        body = page.inner_text("body").lower()
        if any(h in body for h in BLOCK_HINTS):
            page.screenshot(path="blocked.png")
            print("Blocked by bot protection.")
            return 2

        # Some entry pages have a "Schedule Appointment" link first.
        if "number of applicants" not in body:
            link = page.get_by_text("Schedule", exact=False).first
            if link.count():
                link.click()
                page.wait_for_load_state("domcontentloaded")
                page.wait_for_timeout(1500)

        # Fill the form
        try:
            page.locator("input[type=text]").first.fill(APPLICANTS)
            if not pick_category(page):
                print("Category option not found.")
                page.screenshot(path="unexpected.png")
                return 2
            page.get_by_role("button", name="Continue").or_(
                page.locator("input[value=Continue]")).first.click()
            page.wait_for_load_state("domcontentloaded")
            page.wait_for_timeout(2000)
        except Exception as e:
            print(f"Form step failed: {e}")
            page.screenshot(path="unexpected.png")
            return 2

        body = page.inner_text("body").lower()
        if any(h in body for h in BLOCK_HINTS):
            page.screenshot(path="blocked.png")
            print("Blocked after submit.")
            return 2

        if NO_SLOT_TEXT in body:
            print("No slots.")
            return 0

        page.screenshot(path="possible_slot.png")
        print("No 'no slots' message found - possible slot!")
        notify("VFS slot may be available!",
               "The 'no slots' message is gone on the Dutch Accra page. "
               "Go to VFS now and book.", priority="urgent")
        return 0


if __name__ == "__main__":
    sys.exit(main())

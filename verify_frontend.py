from playwright.sync_api import sync_playwright, expect
import time

def verify_frontend():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # 1. Go to Home
        page.goto("http://localhost:8000/")
        expect(page).to_have_title("TaskAI Knowledge Base")

        # 2. Create a Task
        page.fill('input[name="title"]', "Frontend Test Task")
        page.fill('textarea[name="description"]', "Testing the UI flow.")
        page.click('button[type="submit"]')

        # Wait for reload
        page.wait_for_load_state("networkidle")

        # 3. Verify Task in List
        # The new task should be in #list
        task_item = page.locator(".card", has_text="Frontend Test Task")
        expect(task_item).to_be_visible()

        # 4. Click the Task to load Details (HTMX)
        task_item.click()

        # Wait for HTMX to swap content
        # We expect #detail-pane to have the title
        expect(page.locator("#detail-pane h2")).to_have_text("Frontend Test Task")

        # 5. Take Screenshot
        # Create dir
        import os
        os.makedirs("/home/jules/verification", exist_ok=True)
        page.screenshot(path="/home/jules/verification/verification.png")
        print("Screenshot saved.")

        browser.close()

if __name__ == "__main__":
    verify_frontend()

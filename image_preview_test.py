from playwright.sync_api import sync_playwright
from pathlib import Path
import argparse
import base64
import time
import sys
import csv


DEFAULT_URL = "https://www.pixelssuite.com/convert-to-png"
DEFAULT_TIMEOUT_MS = 60000
DEFAULT_SLOW_MO_MS = 0

PNG_1X1_BASE64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMB/6X9wYQAAAAASUVORK5CYII="
)


def configure_stdout():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    except Exception:
        pass


def parse_args():
    parser = argparse.ArgumentParser(
        description="Playwright test: verify image preview after PNG upload"
    )
    parser.add_argument("--url", default=DEFAULT_URL, help="Target page URL")
    parser.add_argument("--png", default="sample.png", help="PNG file to upload")
    parser.add_argument("--out-dir", default="results", help="Screenshot output folder")
    parser.add_argument("--csv", default="execution_results.csv", help="CSV output file")
    parser.add_argument("--headless", action="store_true", default=False)
    parser.add_argument("--timeout-ms", type=int, default=DEFAULT_TIMEOUT_MS)
    parser.add_argument("--slow-mo-ms", type=int, default=DEFAULT_SLOW_MO_MS)
    return parser.parse_args()


def ensure_sample_png(file_path: Path):
    """Create a minimal valid PNG if the sample file does not exist."""
    file_path.parent.mkdir(parents=True, exist_ok=True)
    if not file_path.exists():
        file_path.write_bytes(base64.b64decode(PNG_1X1_BASE64))


def locate_file_input(page, timeout_ms: int):
    """Poll for a visible file input element within the timeout window."""
    deadline = time.time() + (timeout_ms / 1000)
    while time.time() < deadline:
        try:
            locator = page.locator('input[type="file"]').first
            if locator.count() > 0:
                return locator
        except Exception:
            pass
        page.wait_for_timeout(300)
    raise RuntimeError("No file upload input found on the page within the timeout.")


def is_preview_visible(page):
    """
    Evaluate whether a visible media element (img/canvas/svg/video)
    exists in proximity to any element whose text includes 'preview'.
    """
    script = """
    () => {
        const isVisible = (el) => !!(el && el.getClientRects && el.getClientRects().length > 0);

        const previewNodes = Array.from(document.querySelectorAll("body *"))
            .filter(el => el.childElementCount === 0)
            .filter(el => (el.textContent || "").trim().toLowerCase().includes("preview"))
            .filter(el => isVisible(el));

        for (const node of previewNodes) {
            let current = node;
            for (let depth = 0; depth < 6 && current; depth++) {
                const mediaEls = Array.from(
                    current.querySelectorAll("img, canvas, svg, video")
                ).filter(el => isVisible(el));
                if (mediaEls.length > 0) return true;
                current = current.parentElement;
            }
        }
        return false;
    }
    """
    return page.evaluate(script)


def append_csv_result(csv_path: Path, row: dict):
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["file_type", "file_path", "preview_detected", "status", "screenshot"]
    write_header = not csv_path.exists()
    with csv_path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if write_header:
            writer.writeheader()
        writer.writerow({k: row.get(k, "") for k in fieldnames})


def run_test():
    configure_stdout()
    args = parse_args()

    png_path = Path(args.png).resolve()
    out_dir = Path(args.out_dir).resolve()
    csv_path = Path(args.csv).resolve()

    out_dir.mkdir(parents=True, exist_ok=True)
    ensure_sample_png(png_path)

    result = {
        "file_type": "PNG",
        "file_path": str(png_path),
        "preview_detected": False,
        "status": "FAIL",
        "screenshot": "",
    }

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=args.headless, slow_mo=args.slow_mo_ms)
        page = browser.new_page()
        page.set_default_timeout(args.timeout_ms)

        try:
            page.goto(args.url, wait_until="domcontentloaded")
            try:
                page.wait_for_load_state("networkidle", timeout=10000)
            except Exception:
                pass

            file_input = locate_file_input(page, args.timeout_ms)
            file_input.set_input_files(str(png_path))

            # Poll until preview appears or timeout is reached
            deadline = time.time() + (args.timeout_ms / 1000)
            preview_found = False
            while time.time() < deadline:
                if is_preview_visible(page):
                    preview_found = True
                    break
                page.wait_for_timeout(500)

            status = "PASS" if preview_found else "FAIL"
            screenshot_path = out_dir / f"preview_{status.lower()}.png"
            page.screenshot(path=str(screenshot_path), full_page=True)

            result = {
                "file_type": "PNG",
                "file_path": str(png_path),
                "preview_detected": preview_found,
                "status": status,
                "screenshot": str(screenshot_path),
            }

            print("========== TEST RESULT ==========")
            print(f"PNG file        : {png_path}")
            print(f"Preview detected: {preview_found}")
            print(f"Status          : {status}")
            print(f"Screenshot      : {screenshot_path}")
            print(f"CSV             : {csv_path}")

        except Exception as err:
            error_shot = out_dir / "preview_error.png"
            try:
                page.screenshot(path=str(error_shot), full_page=True)
            except Exception:
                pass

            result.update({"screenshot": str(error_shot)})

            print("========== TEST RESULT ==========")
            print(f"PNG file        : {png_path}")
            print("Preview detected: False")
            print("Status          : FAIL")
            print(f"Screenshot      : {error_shot}")
            print(f"CSV             : {csv_path}")
            print(f"Error           : {err}")

        finally:
            browser.close()

    append_csv_result(csv_path, result)


if __name__ == "__main__":
    run_test()

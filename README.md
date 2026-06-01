# test_automation_ui

Playwright-based UI test automation project for verifying the **image preview functionality** of [pixelssuite.com](https://www.pixelssuite.com).

## Prerequisites

- Python 3.11 or 3.12
- Google Chrome (recommended) — or let Playwright install Chromium automatically

## Setup Instructions

1. Extract or clone this repository into a folder on your machine (e.g. `D:\test_automation_ui`)
2. Open Command Prompt and navigate to the folder:
   ```
   cd /d D:\test_automation_ui
   ```
3. Install the required Python dependencies (one-time):
   ```
   pip install -U pip
   pip install playwright openpyxl
   playwright install
   ```

## Running the Automated Test

From inside the project folder, run the following command:

```
python image_preview_test.py --url "https://www.pixelssuite.com/convert-to-png" --slow-mo-ms 2000
```

## Checking the Results

After the test completes:
- Open `execution_results.csv` — it should contain one data row below the header with status `PASS`.
- Open the `results/` folder — it should contain a screenshot file named `preview_pass.png`.

## Command-line Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--url` | https://www.pixelssuite.com/convert-to-png | URL of the page to test |
| `--png` | sample.png | Path to the PNG image to upload |
| `--out-dir` | results | Directory to save screenshots |
| `--csv` | execution_results.csv | Path to the output CSV file |
| `--headless` | False | Run the browser in headless mode |
| `--timeout-ms` | 60000 | Maximum wait time in milliseconds |
| `--slow-mo-ms` | 0 | Slow-motion delay between actions in ms |

## Feature Under Test

**Image Format Conversion (Convert to PNG)** — the test navigates to the convert-to-png page, uploads a PNG file, and verifies that a visible image preview element (img, canvas, svg, or video) appears near a "Preview" label on the page after the upload completes.

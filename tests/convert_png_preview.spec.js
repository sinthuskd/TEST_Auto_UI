const { test, expect } = require('@playwright/test');
const path = require('path');

test('Image Format Conversion - Convert to PNG preview functionality', async ({ page }) => {
  await page.goto('https://www.pixelssuite.com/convert-to-png');
  await page.waitForLoadState('networkidle');

  // Upload PNG file via file input
  const fileInput = page.locator('input[type="file"]').first();
  await fileInput.setInputFiles(path.resolve(__dirname, '../sample.png'));
  await page.waitForTimeout(4000);

  // Assert 1: A preview-related label is visible on the page
  const previewText = page.getByText(/preview/i).first();
  await expect(previewText).toBeVisible();

  // Assert 2: A media element (img or canvas) is visible after upload
  const mediaElement = page.locator('img, canvas').first();
  await expect(mediaElement).toBeVisible();

  // Assert 3: The media element has non-zero rendered dimensions
  const dimensions = await mediaElement.evaluate(el => ({
    width: el.getBoundingClientRect().width,
    height: el.getBoundingClientRect().height
  }));
  expect(dimensions.width).toBeGreaterThan(0);
  expect(dimensions.height).toBeGreaterThan(0);

  console.log(`Preview element rendered at: ${dimensions.width}x${dimensions.height}px`);
});

import { test, expect } from '@playwright/test';

test.describe('Game Filters', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/');
    await expect(page.getByTestId('games-grid')).toBeVisible();
  });

  test('should filter games by category', async ({ page }) => {
    let categoryLabel = '';

    await test.step('Capture a valid category from the first game card', async () => {
      categoryLabel = (await page.getByTestId('game-card').first().getByTestId('game-category').textContent())?.trim() || '';
      expect(categoryLabel.length).toBeGreaterThan(0);
    });

    await test.step('Apply category filter', async () => {
      await page.getByTestId('filter-category-select').selectOption({ label: categoryLabel });
      await expect(page.getByTestId('games-grid')).toBeVisible();
    });

    await test.step('Verify all displayed games match selected category', async () => {
      const cards = page.getByTestId('game-card');
      const count = await cards.count();
      expect(count).toBeGreaterThan(0);

      for (let index = 0; index < count; index++) {
        await expect(cards.nth(index).getByTestId('game-category')).toHaveText(categoryLabel);
      }
    });
  });

  test('should filter games by publisher', async ({ page }) => {
    let publisherLabel = '';

    await test.step('Capture a valid publisher from the first game card', async () => {
      publisherLabel = (await page.getByTestId('game-card').first().getByTestId('game-publisher').textContent())?.trim() || '';
      expect(publisherLabel.length).toBeGreaterThan(0);
    });

    await test.step('Apply publisher filter', async () => {
      await page.getByTestId('filter-publisher-select').selectOption({ label: publisherLabel });
      await expect(page.getByTestId('games-grid')).toBeVisible();
    });

    await test.step('Verify all displayed games match selected publisher', async () => {
      const cards = page.getByTestId('game-card');
      const count = await cards.count();
      expect(count).toBeGreaterThan(0);

      for (let index = 0; index < count; index++) {
        await expect(cards.nth(index).getByTestId('game-publisher')).toHaveText(publisherLabel);
      }
    });
  });

  test('should combine filters and clear them', async ({ page }) => {
    let categoryLabel = '';
    let publisherLabel = '';
    let categoryValue = '';
    let publisherValue = '';
    let initialCount = 0;

    await test.step('Capture baseline game count and first game filter values', async () => {
      const cards = page.getByTestId('game-card');
      initialCount = await cards.count();
      expect(initialCount).toBeGreaterThan(0);

      categoryLabel = (await cards.first().getByTestId('game-category').textContent())?.trim() || '';
      publisherLabel = (await cards.first().getByTestId('game-publisher').textContent())?.trim() || '';
    });

    await test.step('Apply combined category and publisher filters', async () => {
      [categoryValue] = await page.getByTestId('filter-category-select').selectOption({ label: categoryLabel });
      [publisherValue] = await page.getByTestId('filter-publisher-select').selectOption({ label: publisherLabel });
      await expect(page.getByTestId('games-grid')).toBeVisible();
    });

    await test.step('Verify combined filter result consistency', async () => {
      const expectedResponse = await page.request.get(
        `/api/games?categoryId=${categoryValue}&publisherId=${publisherValue}`
      );
      const expectedGames = await expectedResponse.json();

      expect(expectedResponse.ok()).toBeTruthy();
      await expect(page.getByTestId('game-card')).toHaveCount(expectedGames.length);

      const cards = page.getByTestId('game-card');
      const count = await cards.count();
      expect(count).toBe(expectedGames.length);

      for (let index = 0; index < count; index++) {
        await expect(cards.nth(index).getByTestId('game-category')).toHaveText(categoryLabel);
        await expect(cards.nth(index).getByTestId('game-publisher')).toHaveText(publisherLabel);
      }
    });

    await test.step('Clear filters and verify full list is restored', async () => {
      await page.getByTestId('clear-filters-button').click();
      await expect(page.getByTestId('filter-category-select')).toHaveValue('');
      await expect(page.getByTestId('filter-publisher-select')).toHaveValue('');
      await expect(page.getByTestId('game-card')).toHaveCount(initialCount);
    });
  });
});

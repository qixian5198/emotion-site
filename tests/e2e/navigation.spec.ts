import { test, expect } from '@playwright/test';

test.describe('Emotion Site E2E Tests', () => {
  test('should load homepage with correct title', async ({ page }) => {
    await page.goto('/');
    
    // Check page title
    await expect(page).toHaveTitle(/Emotion Site/);
    
    // Check that the header/logo is present
    const header = page.locator('header');
    await expect(header).toBeVisible();
    
    // Check navigation links exist
    const homeLink = page.getByRole('link', { name: /首页|Home/i });
    await expect(homeLink).toBeVisible();
  });

  test('should navigate to diary page', async ({ page }) => {
    await page.goto('/');
    
    // Click on diary link (assuming it's in the header)
    const diaryLink = page.getByRole('link', { name: /日记|Diary/i });
    await diaryLink.click();
    
    // Wait for navigation
    await page.waitForURL('/diary');
    
    // Check diary page content
    const diaryHeader = page.locator('h1, h2').filter({ hasText: /日记|Diary/i });
    await expect(diaryHeader).toBeVisible();
  });

  test('should navigate to profile page', async ({ page }) => {
    await page.goto('/');
    
    const profileLink = page.getByRole('link', { name: /个人资料|Profile/i });
    await profileLink.click();
    
    await page.waitForURL('/profile');
    const profileHeader = page.locator('h1, h2').filter({ hasText: /个人资料|Profile/i });
    await expect(profileHeader).toBeVisible();
  });

  test('should navigate to about page', async ({ page }) => {
    await page.goto('/');
    
    const aboutLink = page.getByRole('link', { name: /关于|About/i });
    await aboutLink.click();
    
    await page.waitForURL('/about');
    const aboutHeader = page.locator('h1, h2').filter({ hasText: /关于|About/i });
    await expect(aboutHeader).toBeVisible();
  });
});

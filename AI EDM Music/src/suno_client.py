"""Browser automation client for Suno AI."""

import asyncio
import time
import json
from typing import Optional, Dict, List
from pathlib import Path
from playwright.async_api import async_playwright, Browser, Page, TimeoutError as PlaywrightTimeoutError

from .config import (
    SUNO_EMAIL,
    SUNO_PASSWORD,
    SUNO_BASE_URL,
    HEADLESS,
    BROWSER_TIMEOUT,
    MAX_RETRIES,
    REQUEST_DELAY
)
from .errors import (
    SunoError,
    AuthenticationError,
    TrackGenerationError,
    TrackDownloadError,
    RateLimitError,
    retry_with_backoff,
    RateLimiter,
    handle_playwright_error
)


class SunoClient:
    """Client for interacting with Suno AI web interface."""
    
    def __init__(self):
        """Initialize the Suno client."""
        self.email = SUNO_EMAIL
        self.password = SUNO_PASSWORD
        self.base_url = SUNO_BASE_URL
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        self.is_authenticated = False
        self.playwright = None
        self.rate_limiter = RateLimiter(max_calls=10, period=60.0)  # 10 calls per minute
    
    async def __aenter__(self):
        """Async context manager entry."""
        await self.start()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close()
    
    @handle_playwright_error
    async def start(self):
        """Start the browser and create a new page."""
        try:
            self.playwright = await async_playwright().start()
            self.browser = await self.playwright.chromium.launch(
                headless=HEADLESS,
                args=['--no-sandbox', '--disable-blink-features=AutomationControlled']
            )
            context = await self.browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            )
            self.page = await context.new_page()
            await self.page.goto(self.base_url, wait_until='networkidle', timeout=BROWSER_TIMEOUT)
            await asyncio.sleep(2)  # Allow page to load
        except Exception as e:
            raise SunoError(f"Failed to start browser: {e}") from e
    
    async def close(self):
        """Close the browser."""
        try:
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()
        except Exception as e:
            print(f"Warning: Error closing browser: {e}")
    
    @retry_with_backoff(max_retries=MAX_RETRIES, exceptions=(SunoError, AuthenticationError))
    @handle_playwright_error
    async def login(self) -> bool:
        """
        Login to Suno AI.
        
        Returns:
            True if login successful, False otherwise
        """
        # Navigate to login page or check if already logged in
        await self.page.goto(f"{self.base_url}/", wait_until='networkidle', timeout=BROWSER_TIMEOUT)
        await asyncio.sleep(2)
        
        # Check if already logged in by looking for user menu or create button
        try:
            # Look for elements that indicate we're logged in
            create_button = await self.page.wait_for_selector(
                'button:has-text("Create")', timeout=5000
            )
            if create_button:
                self.is_authenticated = True
                return True
        except PlaywrightTimeoutError:
            pass
        
        # Try to find login button or link
        login_selectors = [
            'a:has-text("Log in")',
            'button:has-text("Log in")',
            'a:has-text("Sign in")',
            'button:has-text("Sign in")',
            '[data-testid="login-button"]',
            'a[href*="login"]'
        ]
        
        login_element = None
        for selector in login_selectors:
            try:
                login_element = await self.page.wait_for_selector(selector, timeout=3000)
                if login_element:
                    break
            except PlaywrightTimeoutError:
                continue
        
        if login_element:
            await login_element.click()
            await asyncio.sleep(2)
        
        # Fill in email
        email_selectors = [
            'input[type="email"]',
            'input[name="email"]',
            'input[placeholder*="email" i]',
            '#email',
            '[data-testid="email-input"]'
        ]
        
        email_input = None
        for selector in email_selectors:
            try:
                email_input = await self.page.wait_for_selector(selector, timeout=3000)
                if email_input:
                    break
            except PlaywrightTimeoutError:
                continue
        
        if email_input:
            await email_input.fill(self.email)
            await asyncio.sleep(1)
        else:
            raise AuthenticationError("Could not find email input field")
        
        # Fill in password
        password_selectors = [
            'input[type="password"]',
            'input[name="password"]',
            '#password',
            '[data-testid="password-input"]'
        ]
        
        password_input = None
        for selector in password_selectors:
            try:
                password_input = await self.page.wait_for_selector(selector, timeout=3000)
                if password_input:
                    break
            except PlaywrightTimeoutError:
                continue
        
        if password_input:
            await password_input.fill(self.password)
            await asyncio.sleep(1)
        else:
            raise AuthenticationError("Could not find password input field")
        
        # Submit login form
        submit_selectors = [
            'button[type="submit"]',
            'button:has-text("Log in")',
            'button:has-text("Sign in")',
            'button:has-text("Login")',
            '[data-testid="login-submit"]'
        ]
        
        submit_button = None
        for selector in submit_selectors:
            try:
                submit_button = await self.page.wait_for_selector(selector, timeout=3000)
                if submit_button:
                    break
            except PlaywrightTimeoutError:
                continue
        
        if submit_button:
            await submit_button.click()
            await asyncio.sleep(5)  # Wait for login to complete
        else:
            # Try pressing Enter
            await password_input.press('Enter')
            await asyncio.sleep(5)
        
        # Verify login success
        await self.page.goto(f"{self.base_url}/", wait_until='networkidle', timeout=BROWSER_TIMEOUT)
        await asyncio.sleep(3)
        
        # Check for logged-in indicators
        logged_in_indicators = [
            'button:has-text("Create")',
            '[data-testid="create-button"]',
            'a[href*="create"]',
            '.user-menu',
            '[data-testid="user-menu"]'
        ]
        
        for indicator in logged_in_indicators:
            try:
                element = await self.page.wait_for_selector(indicator, timeout=5000)
                if element:
                    self.is_authenticated = True
                    return True
            except PlaywrightTimeoutError:
                continue
        
        # If we got here, login might have failed
        raise AuthenticationError("Login failed - could not find logged-in indicators")
    
    @retry_with_backoff(max_retries=MAX_RETRIES, exceptions=(SunoError, TrackGenerationError))
    @handle_playwright_error
    async def create_track(
        self,
        prompt: str,
        lyrics: Optional[str] = None,
        title: Optional[str] = None,
        custom_mode: bool = True
    ) -> Dict:
        """
        Create a track using Suno AI.
        
        Args:
            prompt: Text prompt describing the track
            lyrics: Optional lyrics for the track
            title: Optional title for the track
            custom_mode: Whether to use custom mode
        
        Returns:
            Dictionary containing track information
        """
        # Apply rate limiting
        await self.rate_limiter.acquire()
        
        if not self.is_authenticated:
            success = await self.login()
            if not success:
                raise AuthenticationError("Authentication required. Please login first.")
        
        # Navigate to create page
        await self.page.goto(f"{self.base_url}/create", wait_until='networkidle', timeout=BROWSER_TIMEOUT)
        await asyncio.sleep(3)
        
        # Look for mode selection (Simple vs Custom)
        if custom_mode:
            custom_selectors = [
                'button:has-text("Custom")',
                '[data-testid="custom-mode"]',
                'input[value="custom"]'
            ]
            for selector in custom_selectors:
                try:
                    custom_btn = await self.page.wait_for_selector(selector, timeout=3000)
                    if custom_btn:
                        await custom_btn.click()
                        await asyncio.sleep(1)
                        break
                except PlaywrightTimeoutError:
                    continue
        
        # Fill in title if provided
        if title:
            title_selectors = [
                'input[placeholder*="title" i]',
                'input[name="title"]',
                '#title',
                '[data-testid="title-input"]'
            ]
            for selector in title_selectors:
                try:
                    title_input = await self.page.wait_for_selector(selector, timeout=3000)
                    if title_input:
                        await title_input.fill(title)
                        await asyncio.sleep(1)
                        break
                except PlaywrightTimeoutError:
                    continue
        
        # Fill in prompt/description
        prompt_selectors = [
            'textarea[placeholder*="describe" i]',
            'textarea[placeholder*="prompt" i]',
            'textarea[name="prompt"]',
            'textarea[name="description"]',
            '#prompt',
            '#description',
            '[data-testid="prompt-input"]'
        ]
        
        prompt_input = None
        for selector in prompt_selectors:
            try:
                prompt_input = await self.page.wait_for_selector(selector, timeout=3000)
                if prompt_input:
                    break
            except PlaywrightTimeoutError:
                continue
        
        if prompt_input:
            await prompt_input.fill(prompt)
            await asyncio.sleep(1)
        else:
            raise TrackGenerationError("Could not find prompt input field")
        
        # Fill in lyrics if provided
        if lyrics:
            lyrics_selectors = [
                'textarea[placeholder*="lyrics" i]',
                'textarea[name="lyrics"]',
                '#lyrics',
                '[data-testid="lyrics-input"]'
            ]
            for selector in lyrics_selectors:
                try:
                    lyrics_input = await self.page.wait_for_selector(selector, timeout=3000)
                    if lyrics_input:
                        await lyrics_input.fill(lyrics)
                        await asyncio.sleep(1)
                        break
                except PlaywrightTimeoutError:
                    continue
        
        # Submit the form
        submit_selectors = [
            'button:has-text("Create")',
            'button:has-text("Generate")',
            'button[type="submit"]',
            '[data-testid="create-button"]',
            '[data-testid="generate-button"]'
        ]
        
        submit_button = None
        for selector in submit_selectors:
            try:
                submit_button = await self.page.wait_for_selector(selector, timeout=3000)
                if submit_button:
                    # Check if button is enabled
                    is_disabled = await submit_button.get_attribute('disabled')
                    if not is_disabled:
                        break
            except PlaywrightTimeoutError:
                continue
        
        if submit_button:
            await submit_button.click()
            await asyncio.sleep(2)
        else:
            raise TrackGenerationError("Could not find submit button or button is disabled")
        
        # Wait for generation to start and get track ID
        # Monitor for track creation indicators
        await asyncio.sleep(5)
        
        # Try to intercept API calls or monitor page for track information
        # This is a simplified version - actual implementation may need to monitor network requests
        track_info = {
            "prompt": prompt,
            "lyrics": lyrics,
            "title": title,
            "status": "generating",
            "created_at": time.time()
        }
        
        return track_info
    
    async def get_track_status(self, track_id: str) -> Dict:
        """
        Get the status of a track.
        
        Args:
            track_id: Track ID
        
        Returns:
            Dictionary containing track status and information
        """
        # Navigate to track page or use API if available
        # This is a placeholder - actual implementation depends on Suno's interface
        await self.page.goto(f"{self.base_url}/song/{track_id}", wait_until='networkidle')
        await asyncio.sleep(2)
        
        # Extract track information from the page
        # This would need to be adapted based on actual page structure
        return {
            "id": track_id,
            "status": "unknown"
        }
    
    @retry_with_backoff(max_retries=MAX_RETRIES, exceptions=(SunoError, TrackDownloadError))
    @handle_playwright_error
    async def download_track(self, track_id: str, output_dir: Path) -> Optional[Path]:
        """
        Download a track.
        
        Args:
            track_id: Track ID
            output_dir: Directory to save the track
        
        Returns:
            Path to downloaded file if successful
        """
        # Apply rate limiting
        await self.rate_limiter.acquire()
        
        try:
            # Navigate to track page
            await self.page.goto(f"{self.base_url}/song/{track_id}", wait_until='networkidle', timeout=BROWSER_TIMEOUT)
            await asyncio.sleep(3)
            
            # Look for download button
            download_selectors = [
                'button:has-text("Download")',
                'a:has-text("Download")',
                '[data-testid="download-button"]',
                'button[aria-label*="download" i]'
            ]
            
            download_button = None
            for selector in download_selectors:
                try:
                    download_button = await self.page.wait_for_selector(selector, timeout=5000)
                    if download_button:
                        break
                except PlaywrightTimeoutError:
                    continue
            
            if download_button:
                # Set up download handler
                async with self.page.expect_download(timeout=30000) as download_info:
                    await download_button.click()
                
                download = await download_info.value
                output_path = output_dir / f"{track_id}.mp3"
                await download.save_as(output_path)
                
                # Verify download
                if not output_path.exists() or output_path.stat().st_size == 0:
                    raise TrackDownloadError(f"Downloaded file is empty or doesn't exist: {output_path}")
                
                return output_path
            else:
                raise TrackDownloadError(f"Could not find download button for track {track_id}")
                
        except TrackDownloadError:
            raise
        except Exception as e:
            raise TrackDownloadError(f"Error downloading track {track_id}: {e}") from e
    
    async def wait_for_track_completion(
        self,
        track_id: str,
        max_wait_time: int = 300,
        check_interval: int = 10
    ) -> bool:
        """
        Wait for a track to finish generating.
        
        Args:
            track_id: Track ID
            max_wait_time: Maximum time to wait in seconds
            check_interval: Interval between status checks in seconds
        
        Returns:
            True if track completed, False if timeout
        """
        start_time = time.time()
        last_status = None
        
        while time.time() - start_time < max_wait_time:
            try:
                # Apply rate limiting for status checks
                await self.rate_limiter.acquire()
                
                status_info = await self.get_track_status(track_id)
                current_status = status_info.get("status")
                
                # Only print status if it changed
                if current_status != last_status:
                    print(f"Track {track_id} status: {current_status}")
                    last_status = current_status
                
                if current_status in ["complete", "finished", "completed"]:
                    return True
                elif current_status in ["failed", "error", "cancelled"]:
                    raise TrackGenerationError(f"Track generation failed with status: {current_status}")
                
                await asyncio.sleep(check_interval)
            except TrackGenerationError:
                raise
            except Exception as e:
                print(f"Error checking track status: {e}")
                await asyncio.sleep(check_interval)
        
        raise TrackGenerationError(f"Track generation timed out after {max_wait_time} seconds")


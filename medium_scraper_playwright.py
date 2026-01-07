import sys
import time
import os
from datetime import datetime
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

def setup_browser():
    """
    Sets up Playwright browser with persistent context to maintain login sessions.
    Returns the playwright instance, browser, and context.
    """
    print("Setting up browser (Playwright Chromium)...")
    print("NOTE: A browser window will open. Please allow it to run.")
    
    try:
        playwright = sync_playwright().start()
        
        # Create a persistent context directory to save login sessions
        context_path = os.path.join(os.getcwd(), "playwright_profile")
        
        # Launch browser with persistent context
        browser = playwright.chromium.launch_persistent_context(
            context_path,
            headless=False,  # Keep visible for manual login
            args=[
                '--disable-blink-features=AutomationControlled',
            ],
            viewport={'width': 1280, 'height': 720},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        
        print("Playwright browser setup successful.")
        return playwright, browser
    except Exception as e:
        print(f"Browser setup failed: {e}")
        return None, None

def generate_html(articles, username):
    """
    Generates an HTML file from the list of articles.
    """
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Medium Articles - {username}</title>
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                line-height: 1.6;
                color: #333;
                max-width: 800px;
                margin: 0 auto;
                padding: 20px;
                background-color: #f9f9f9;
            }}
            h1 {{
                color: #2c3e50;
                border-bottom: 2px solid #eaeaea;
                padding-bottom: 10px;
                text-align: center;
            }}
            .article-card {{
                background: white;
                border-radius: 8px;
                padding: 20px;
                margin-bottom: 20px;
                box-shadow: 0 2px 5px rgba(0,0,0,0.05);
                transition: transform 0.2s;
            }}
            .article-card:hover {{
                transform: translateY(-2px);
                box-shadow: 0 4px 10px rgba(0,0,0,0.1);
            }}
            .article-title {{
                font-size: 1.5em;
                margin-bottom: 10px;
            }}
            .article-title a {{
                color: #2980b9;
                text-decoration: none;
            }}
            .article-title a:hover {{
                text-decoration: underline;
            }}
            .article-date {{
                color: #7f8c8d;
                font-size: 0.9em;
                margin-bottom: 15px;
            }}
            .article-summary {{
                color: #444;
            }}
            .footer {{
                text-align: center;
                margin-top: 40px;
                color: #95a5a6;
                font-size: 0.8em;
            }}
        </style>
    </head>
    <body>
        <h1>Articles by @{username} (Total: {len(articles)})</h1>
        <div class="articles-container">
    """
    
    for article in articles:
        html_content += f"""
            <div class="article-card">
                <div class="article-title">
                    <a href="{article['link']}" target="_blank">{article['title']}</a>
                </div>
                <div class="article-date">{article['date']}</div>
                <div class="article-summary">{article['summary']}</div>
            </div>
        """
        
    html_content += f"""
        </div>
        <div class="footer">
            Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        </div>
    </body>
    </html>
    """
    
    filename = f"articles_{username}_playwright.html"
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f"\nSuccessfully generated HTML file: {filename}")
    except Exception as e:
        print(f"Error writing HTML file: {e}")

def scrape_medium_articles(username, limit=10):
    playwright, browser = setup_browser()
    if not playwright or not browser:
        return

    username = username.lstrip('@')
    url = f"https://medium.com/@{username}"
    
    # Check if profile exists (first time vs returning user)
    profile_path = os.path.join(os.getcwd(), "playwright_profile")
    is_first_time = not os.path.exists(profile_path) or len(os.listdir(profile_path)) == 0
    
    # Get the first (and only) page from persistent context
    page = browser.pages[0] if browser.pages else browser.new_page()
    
    print(f"Navigating to {url}...")
    page.goto(url, wait_until='domcontentloaded')
    
    # Smart timeout: 20 seconds for first login, skip if profile exists
    if is_first_time:
        print("\n" + "="*60)
        print("FIRST TIME SETUP: The browser is now open.")
        print("Please log in to Medium if needed.")
        print("Scraping will start AUTOMATICALLY in 20 seconds...")
        print("="*60 + "\n")
        time.sleep(20)
    else:
        print("\n" + "="*60)
        print("Profile detected - skipping login wait.")
        print("Starting scraping immediately...")
        print("="*60 + "\n")
        time.sleep(2)  # Just a brief pause for page to stabilize
    
    # Save debug HTML
    with open("debug.html", "w", encoding="utf-8") as f:
        f.write(page.content())
    print("Saved page source to debug.html")
    
    articles_data = []
    seen_links = set()  # START: O(1) deduplication
    
    print(f"Scraping articles (target: {limit}). This may take a moment...")
    
    last_article_count = 0
    no_new_articles_count = 0
    
    # Track element count to optimize processing of new items
    last_element_count = 0
    
    try:
        while len(articles_data) < limit:
            # Wait for articles to be present
            try:
                page.wait_for_selector('article', timeout=5000)
            except PlaywrightTimeout:
                print("No article elements found. Checking for error page...")
                if "500" in page.title() or "Error" in page.title():
                    print("Detected error page. Stopping scrape.")
                    break
            
            # Extract all visible articles
            articles_elements = page.locator('article').all()
            current_element_count = len(articles_elements)
            
            print(f"Found {current_element_count} visible articles. Processing...")
            
            # OPTIMIZATION: Process only new elements if count strictly increased
            # If count didn't increase, we have no new elements in DOM to parse
            if current_element_count <= last_element_count:
                print("  > No new articles in DOM. Skipping processing...")
                # Skip the loop entirely
                start_index = current_element_count 
            else:
                start_index = last_element_count
                print(f"  > Processing new articles (from index {start_index} to {current_element_count})...")
            
            processed_in_iteration = 0
            
            # Loop through potentially new articles
            for idx in range(start_index, current_element_count):
                element = articles_elements[idx]
                try:
                    # Title is usually in an h2
                    title_locator = element.locator('h2').first
                    if not title_locator.count():
                        # print(f"  Article {idx+1}: Skipped (no h2 title found)")
                        continue
                        
                    title = title_locator.inner_text()
                    # print(f"  Article {idx+1}: Found title: '{title[:50]}...'")  
                    
                    # Link - Use the same strategy as the working Selenium version
                    # Get the parent of h2, if it's not an <a>, find first <a> with href
                    link = ""
                    try:
                        # Get the parent element of the h2
                        parent_locator = title_locator.locator('xpath=..')
                        target_locator = None
                        
                        if parent_locator.count():
                            # Check if parent is an anchor tag
                            tag_name = parent_locator.evaluate('el => el.tagName.toLowerCase()')
                            if tag_name == 'a':
                                target_locator = parent_locator
                        
                        # If parent is not link, try finding first <a> in article
                        if not target_locator:
                             link_locator = element.locator('a[href]').first
                             if link_locator.count():
                                 target_locator = link_locator
                        
                        if target_locator:
                            # Use JavaScript to get the absolute URL (resolved by browser)
                            # This handles subdomains (coachtony.medium.com) and relative paths correctly
                            link = target_locator.evaluate("el => el.href")
                            
                            # Clean up query parameters
                            if "?" in link:
                                link = link.split("?")[0]
                            
                            # print(f"  Article {idx+1}: Found link: {link}")
                        else:
                             # print(f"  Article {idx+1}: No link found")
                             pass
                             
                    except Exception as e:
                        print(f"  Article {idx+1}: Error extracting link: {e}")
                        pass
                    
                    # Dedup with SET (O(1)) check
                    if not link:
                         pass
                    elif link in seen_links:
                         # Optimized: silent skip or minimal log
                         # print(f"  Article {idx+1}: Skipped (duplicate)")
                         pass
                    else:
                        # Only extract details for NEW valid links
                        
                        # Date
                        date_str = "Date not found"
                        try:
                            text_content = element.inner_text().split('\n')
                            for line in text_content:
                                if "ago" in line or any(m in line for m in ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]):
                                    date_str = line
                                    break
                        except:
                            date_str = "Unknown Date"
                        
                        # Summary
                        try:
                            full_text = element.inner_text()
                            summary_text = full_text.replace(title, "").strip()
                            # Simply clean up extra whitespace
                            summary = " ".join(summary_text.split())
                            summary = summary[:200] + "..." if len(summary) > 200 else summary
                        except:
                            summary = "No summary available"
                        
                        articles_data.append({
                            'title': title,
                            'link': link,
                            'date': date_str,
                            'summary': summary
                        })
                        seen_links.add(link)
                        processed_in_iteration += 1
                        print(f"  Article {idx+1}: ✓ Added '{title[:30]}...'")
                        
                    if len(articles_data) >= limit:
                        break
                        
                except Exception as e:
                    # Skip problematic elements
                    print(f"  Article {idx+1}: Error - {e}")
                    continue
            
            # Update last_element_count to match what we have seen
            last_element_count = len(articles_elements)
            
            print(f"Collected {len(articles_data)} unique articles so far...")
            
            if len(articles_data) >= limit:
                break
            
            # Check if we're stuck (no new articles in this iteration)
            if len(articles_data) == last_article_count:
                no_new_articles_count += 1
            else:
                no_new_articles_count = 0
                last_article_count = len(articles_data)
            
            # If stuck for 3 iterations, we've likely reached the end
            if no_new_articles_count >= 3:
                print("No new articles found after multiple scroll attempts. Reached end of profile.")
                break
            
            # Scroll to load more articles
            # Playwright's evaluate is more reliable than execute_script
            page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
            time.sleep(1.5)
            
            # Small scroll back to trigger lazy loading
            page.evaluate('window.scrollBy(0, -100)')
            time.sleep(0.3)
            page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
            
            # Wait for potential new content
            print("Waiting for more articles to load...")
            time.sleep(2)
            
            # Wait for network to be idle (more efficient than fixed sleep)
            try:
                page.wait_for_load_state('networkidle', timeout=3000)
            except PlaywrightTimeout:
                pass  # Continue even if network doesn't become idle
    
    except Exception as e:
        print(f"\n⚠️  Error during scraping: {e}")
        print(f"Saving {len(articles_data)} articles collected so far...")
    finally:
        # Always close browser and save data
        try:
            browser.close()
            playwright.stop()
        except:
            pass  # Browser may already be closed
    
    print(f"\nTotal articles extracted: {len(articles_data)}")
    
    # Print to console
    for article in articles_data:
        print(f"Title: {article['title']}")
        print(f"Link:  {article['link']}")
        print(f"Summary: {article['summary']}")
        print(f"Date:  {article['date']}")
        print("-" * 80)

    if articles_data:
        generate_html(articles_data, username)
    else:
        print("No articles found.")


if __name__ == "__main__":
    target_user = None
    limit = None
    
    # 1. Check for Username via CLI
    if len(sys.argv) > 1:
        target_user = sys.argv[1]
    
    # 2. Check for Limit via CLI
    if len(sys.argv) > 2:
        try:
            limit = int(sys.argv[2])
        except ValueError:
            print("Invalid limit arg provided.")

    # 3. If no username via CLI, ask interactively
    if target_user is None:
        user_input = input("Enter Medium username (Press Enter for default 'coachtony'): ")
        if user_input.strip() == "":
            target_user = "coachtony"
            print(f"Using default: @{target_user}")
        else:
            target_user = user_input.strip().lstrip('@')
            print(f"Target User: @{target_user}")

    # 4. If no limit via CLI, ask interactively
    if limit is None:
        try:
            user_input = input("Enter number of articles to scrape (Press Enter to scrape ALL): ")
            if user_input.strip() == "":
                limit = 100000  # Large number to represent "All"
                print("Selected: ALL articles")
            else:
                limit = int(user_input)
                print(f"Selected: {limit} articles")
        except ValueError:
            print("Invalid input. Defaulting to 100.")
            limit = 100
            
    scrape_medium_articles(target_user, limit=limit)

import sys
import time
import os
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
import undetected_chromedriver as uc

def setup_driver():
    """
    Sets up the Selenium driver using undetected_chromedriver to bypass Cloudflare.
    Uses a local profile to persist login sessions.
    """
    print("Setting up browser driver (Undetected Chrome)...")
    print("NOTE: A browser window will open. Please allow it to run.")
    try:
        options = uc.ChromeOptions()
        # Create a local profile directory in the current folder
        profile_path = os.path.join(os.getcwd(), "chrome_profile")
        options.add_argument(f"--user-data-dir={profile_path}")
        options.add_argument("--disable-gpu")
        # options.add_argument("--headless") # Keep visible for manual login
        
        driver = uc.Chrome(options=options)
        print("Chrome driver setup successful.")
        return driver
    except Exception as e:
        print(f"Chrome setup failed: {e}.")
        return None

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
                max_width: 800px;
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
    
    filename = f"articles_{username}_advanced.html"
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f"\nSuccessfully generated HTML file: {filename}")
    except Exception as e:
        print(f"Error writing HTML file: {e}")

def scrape_medium_articles(username, limit=10):
    driver = setup_driver()
    if not driver:
        return

    username = username.lstrip('@')
    url = f"https://medium.com/@{username}"
    
    print(f"Navigating to {url}...")
    driver.get(url)
    
    print("\n" + "="*60)
    print("IMPORTANT: The browser is now open.")
    print("If you need to log in or solve a Captcha, please do so now.")
    print("Scraping will start AUTOMATICALLY in 10 seconds...")
    print("="*60 + "\n")
    time.sleep(10)
    
    with open("debug.html", "w", encoding="utf-8") as f:
        f.write(driver.page_source)
    print("Saved page source to debug.html")
    
    articles_data = []
    scrolldown_script = "window.scrollTo(0, document.body.scrollHeight);"
    
    print(f"Scraping articles (target: {limit}). This may take a moment...")
    
    print(f"Scraping articles (target: {limit}). This may take a moment...")
    
    last_height = driver.execute_script("return document.body.scrollHeight")
    
    while len(articles_data) < limit:
        # Extract articles currently visible
        articles_elements = driver.find_elements(By.TAG_NAME, "article")
        
        if not articles_elements:
             print("No article elements found on current view.")
             # Check for error page
             if "500" in driver.title or "Error" in driver.title:
                 print("Detected error page. Stopping scrape.")
                 break

        print(f"Found {len(articles_elements)} visible articles. Processing...")

        # Process found elements immediately
        new_articles_count = 0
        for element in articles_elements:
            try:
                # Title is usually in an h2
                try:
                    title_elem = element.find_element(By.TAG_NAME, "h2")
                    title = title_elem.text
                except:
                    continue # Skip if no title
                
                # Link
                try:
                    link_elem = title_elem.find_element(By.XPATH, "./..")
                    if link_elem.tag_name != 'a':
                         link_elem = element.find_element(By.CSS_SELECTOR, "a[href]")
                    link = link_elem.get_attribute("href")
                    if "?" in link:
                        link = link.split("?")[0]
                except:
                    link = ""
                
                # Date
                try:
                     text_content = element.text.split('\n')
                     date_str = "Date not found"
                     for line in text_content:
                         if "ago" in line or any(m in line for m in ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]):
                             date_str = line
                             break
                except:
                    date_str = "Unknown Date"
                
                # Summary
                try:
                    full_text = element.text
                    summary_text = full_text.replace(title, "").strip()
                    summary = summary_text[:200] + "..."
                except:
                    summary = "No summary available"

                # Dedup and Add
                if not any(a['link'] == link for a in articles_data):
                    articles_data.append({
                        'title': title,
                        'link': link,
                        'date': date_str,
                        'summary': summary
                    })
                    new_articles_count += 1
                    
                if len(articles_data) >= limit:
                    break
                    
            except Exception as e:
                # Stale element or other error
                continue
        
        print(f"Collected {len(articles_data)} unique articles so far...")
        
        if len(articles_data) >= limit:
            break

        # More robust scrolling strategy
        # Scroll nicely to the bottom to trigger lazy loading
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)
        
        # Sometimes a little nudge up helps trigger listeners
        driver.execute_script("window.scrollBy(0, -100);")
        time.sleep(0.5)
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        
        # Wait for potential content load
        print("Waiting for more articles to load...")
        time.sleep(4) 
        
        new_height = driver.execute_script("return document.body.scrollHeight")
        
        # Check if we are really stuck (height didn't change AND no new articles found in this pass)
        if new_height == last_height:
            print("Page height didn't change. Waiting a bit longer...")
            time.sleep(5)
            new_height = driver.execute_script("return document.body.scrollHeight")
            
            if new_height == last_height:
                print("No new content loaded. reached end of profile?")
                # One last desperate scroll attempt
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight - 500);")
                time.sleep(1)
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(5)
                new_height = driver.execute_script("return document.body.scrollHeight")
                
                if new_height == last_height:
                    print("Stopping: No more articles could be loaded.")
                    break
                    
        last_height = new_height

    driver.quit()
    
    print(f"\nTotal articles extracted: {len(articles_data)}")
    
    # Print to console as requested originally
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
                limit = 100000 # Large number to represent "All"
                print("Selected: ALL articles")
            else:
                limit = int(user_input)
                print(f"Selected: {limit} articles")
        except ValueError:
            print("Invalid input. Defaulting to 100.")
            limit = 100
            
    scrape_medium_articles(target_user, limit=limit)

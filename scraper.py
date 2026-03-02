import pandas as pd
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By

print("1. Turning on the Visible Robot Browser...")
service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service)

# We use a 'set' so it automatically ignores duplicates!
assessment_urls = set()

try:
    print("2. Opening the SHL Product Catalog...")
    # Updated to match the exact URL from your screenshot
    driver.get("https://www.shl.com/products/product-catalog/")
    
    print("\n" + "="*60)
    print("🚨 YOUR TURN! YOU HAVE 180 SECONDS! 🚨")
    print("1. Close the Cookie Banner at the bottom if it appears.")
    print("2. Scroll down to the bottom of the assessment list.")
    print("3. Click the 'Next >' button.")
    print("4. Wait 1 or 2 seconds for the new page to load.")
    print("5. Repeat! Keep clicking 'Next >' until you reach Page 32!")
    print("="*60 + "\n")
    
    # 3-Minute Countdown Timer (180 seconds)
    for i in range(180, 0, -1):
        print(f"Time remaining: {i} seconds... Vacuumed {len(assessment_urls)} unique links so far!   ", end='\r')
        
        try:
            # The robot vacuums up all the links currently on your screen
            links = driver.find_elements(By.TAG_NAME, 'a')
            for link in links:
                href = link.get_attribute('href')
                
                # If the link looks like an assessment product, save it to the vault!
                if href and 'product-catalog/view/' in href:
                    assessment_urls.add(href) 
        except:
            # If the page glitches while loading, ignore it and keep vacuuming
            pass
            
        time.sleep(1)
        
    print(f"\n\n3. TIME IS UP! You collected {len(assessment_urls)} unique assessments!")

    if len(assessment_urls) >= 377:
        print("🎉 AMAZING! You hit the SHL requirement of 377+ assessments!")
    else:
        print("⚠️ You didn't quite hit 377. You might need to run it again and click faster!")

    if len(assessment_urls) > 0:
        print("4. Saving to scraped_catalog.csv...")
        df = pd.DataFrame({"Assessment_url": list(assessment_urls)})
        df.to_csv("scraped_catalog.csv", index=False)
        print("SUCCESS! The catalog is saved.")

finally:
    driver.quit()
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
import time
import random
import pandas as pd
import os

# Initialize Chrome Driver
driver = uc.Chrome()

def get_details(url):
    try:
        driver.get(url)
        # Safe sleep time for full page load (Critical for bypassing anti-bot systems)
        time.sleep(random.uniform(5, 7))
        data = {'Listing_URL': url}

        # --- ROBUST PRICE EXTRACTION SYSTEM ---
        price_found = False
        selectors = [
            "span.color-red.font-default-plusplus",
            "div.product-price",
            "//span[contains(@class, 'price')]",
            "//div[contains(@class, 'price')]",
            "//span[contains(@class, 'color-red')]"
        ]

        for sel in selectors:
            try:
                if sel.startswith("//"):
                    element = driver.find_element(By.XPATH, sel)
                else:
                    element = driver.find_element(By.CSS_SELECTOR, sel)

                txt = element.text.strip()
                if txt and any(char.isdigit() for char in txt):
                    # Numerical data cleaning: removing currency and formatting
                    clean_price = txt.replace("TL", "").replace(".", "").replace(",", "").strip()
                    data['Price'] = clean_price
                    price_found = True
                    break
            except:
                continue

        if not price_found: data['Price'] = "Not Found"

        # --- EXTRACTING ALL VEHICLE SPECIFICATIONS ---
        items = driver.find_elements(By.CLASS_NAME, "property-item")
        for item in items:
            try:
                key = item.find_element(By.CLASS_NAME, "property-key").text.replace(":", "").strip()
                value = item.find_element(By.CLASS_NAME, "property-value").text.strip()
                data[key] = value
            except:
                continue

        return data
    except Exception as e:
        print(f"Error fetching details for {url}: {e}")
        return None


# MAIN CONFIGURATION
output_file = "car_market_dataset_1000.csv"
all_ads = []
target_count = 1000

try:
    print(f"Operation started! Target: {target_count} listings.")
    driver.get("https://www.arabam.com/ikinci-el/otomobil?yearMin=2000")
    time.sleep(10) # Initial wait for verification

    for page in range(1, 55):  
        print(f"\n--- SCANNING PAGE {page} ---")
        driver.get(f"https://www.arabam.com/ikinci-el/otomobil?yearMin=2000&page={page}")
        time.sleep(5)

        all_links = driver.find_elements(By.TAG_NAME, "a")
        ad_urls = list(set([l.get_attribute("href") for l in all_links if
                            l.get_attribute("href") and "/ilan/" in l.get_attribute("href")]))

        print(f"{len(ad_urls)} links found on this page. Processing...")

        for url in ad_urls:
            res = get_details(url)
            if res:
                all_ads.append(res)
                # Display status in console
                print(f"Record: {len(all_ads)} | Brand: {res.get('Marka', 'N/A')} | Price: {res.get('Price')}")

            if len(all_ads) >= target_count: break

        # Automated Data Backup: Save progress after each page
        pd.DataFrame(all_ads).to_csv(output_file, index=False, encoding="utf-8-sig")
        print(f"--- Page {page} saved. Total Data: {len(all_ads)} ---")

        if len(all_ads) >= target_count: break

finally:
    print(f"\nOperation Completed! Total {len(all_ads)} listings scraped and saved to {output_file}.")
    driver.quit()
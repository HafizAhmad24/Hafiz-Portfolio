from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time
import csv
import os
import datetime

# Setup Chrome browser
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
driver.maximize_window()

# Open Google Maps
driver.get("https://www.google.com/maps")
time.sleep(3)

# Search for your keyword
search_box = driver.find_element(By.ID, "searchboxinput")
search_box.send_keys("personal injury attorneys in San Antonio, Texas")
search_box.send_keys(Keys.ENTER)
time.sleep(5)

# Scroll to load more listings
scroll_container = WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.CLASS_NAME, "m6QErb"))
)

for _ in range(20):  # More scrolls for more results
    driver.execute_script("arguments[0].scrollBy(0, 1000);", scroll_container)
    time.sleep(2)

# Store results
results = []
seen_names = set()

# Start scraping
for i in range(100):
    try:
        cards = WebDriverWait(driver, 10).until(
            EC.presence_of_all_elements_located((By.CLASS_NAME, "hfpxzc"))
        )
        if i >= len(cards):
            break

        cards[i].click()
        time.sleep(5)

        # Business Name
        try:
            name = WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((By.CLASS_NAME, "DUwDvf"))
            ).text
        except:
            name = "N/A"

        if name in seen_names or name == "N/A":
            continue
        seen_names.add(name)

        # Category
        try:
            category = driver.find_element(By.CLASS_NAME, "DkEaL").text
        except:
            category = "N/A"

        # Address
        try:
            address = driver.find_element(By.XPATH, "//button[contains(@aria-label, 'Address')]/div[1]/div[2]").text
        except:
            address = "N/A"

        # Phone
        try:
            phone = driver.find_element(By.XPATH, "//button[contains(@aria-label, 'Phone number')]/div[1]/div[2]").text
        except:
            phone = "N/A"

        # Website
        try:
            website = driver.find_element(By.XPATH, "//a[contains(@aria-label, 'Website')]").get_attribute("href")
        except:
            website = "N/A"

        # Hours
        try:
            hours_button = driver.find_element(By.XPATH, "//button[contains(@aria-label, 'Open hours')]")
            hours_button.click()
            time.sleep(2)
            hours = driver.find_element(By.CLASS_NAME, "cX2WmPgCkHi__content").text
        except:
            hours = "N/A"

        # Append to results
        results.append([name, category, address, phone, website, hours])
        print(f"[{len(results)}] ✅ Scraped: {name}")

        # Back to list
        driver.get("https://www.google.com/maps/search/personal+injury+attorneys+in+San+Antonio,+Texas")
        time.sleep(5)

    except Exception as e:
        print(f"[{i+1}] ❌ Error: {e}")
        continue

# Save CSV with unique filename
timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
filename = f"google_maps_data_{timestamp}.csv"

if results:
    with open(filename, "w", newline="", encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["Name", "Category", "Address", "Phone", "Website", "Hours"])
        writer.writerows(results)

    print(f"\n✅ Done! {len(results)} businesses saved to '{filename}'")
    os.startfile(filename)  # Opens the file automatically on Windows
else:
    print("⚠️ No data scraped.")

driver.quit()

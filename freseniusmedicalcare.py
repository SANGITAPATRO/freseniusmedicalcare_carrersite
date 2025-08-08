import time
import traceback
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
# Constants
URL = "https://jobs.freseniusmedicalcare.com/"
CSV_FILE = 'freseniusmedicalcare_openings.csv'

# Chrome options
options = webdriver.ChromeOptions()
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')
options.add_argument('--start-maximized')
options.add_experimental_option("excludeSwitches", ["enable-automation"])
options.add_experimental_option('useAutomationExtension', False)

# Data dictionary
freseniusmedicalcare = {
    "Job Title": [],
    "Location": [],
    "Category": [],
    "URL": []
}

def cookies(driver):

    try:
        cookie_btn = WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Accept all')]"))
        )
        cookie_btn.click()
        print("✅ Accepted cookies.")
    except:
        print("ℹ️ No cookie banner.")

# def extract_job_desc(driver):
#     """Extract address/job desc from job detail page."""
#     try:
#         element = driver.find_element(
#             By.XPATH,
#             "//div[contains(@class, 'description')]/p/span"
#         )
#         return element.text.strip()
#     except:
#         return ""

def get_all_jobs():
    print("🚀 Launching browser...")
    driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=options)

    try:
        driver.get(URL)
        time.sleep(5)
        cookies(driver)

        while True:
            time.sleep(3)

            job_cards = driver.find_elements(By.XPATH, "//div[contains(@class, 'card')]/ul/li/div")
            print(f"🔍 Found {len(job_cards)} jobs on this page.")

            for card in job_cards:
                try:
                    title_elem = card.find_element(By.XPATH, ".//h3/a")
                    category_elem = card.find_element(By.XPATH, ".//following::div[contains(@class, 'results-list__categories')]/span")
                    job_url = title_elem.get_attribute("href")

                    job_title = title_elem.text.strip()
                    category = category_elem.text.strip()

                    # Open job detail in new tab
                    driver.execute_script("window.open(arguments[0]);", job_url)
                    time.sleep(2)
                    driver.switch_to.window(driver.window_handles[-1])
                    time.sleep(5)

                    # Extract job details
                    loc_elements = driver.find_elements(
                    By.XPATH,"//p[contains(., 'Address:')]/span[normalize-space()] | ""//p[contains(., 'Address:')]/following-sibling::ul[1]/li")

                    # Extract text and join with commas
                    location = ", ".join([loc.text.strip() for loc in loc_elements if loc.text.strip()])

                    # Extract job
                    # job_desc = extract_job_desc(driver)

                    # Close detail tab and return
                    driver.close()
                    driver.switch_to.window(driver.window_handles[0])
                    time.sleep(2)

                    # Append data
                    freseniusmedicalcare["Job Title"].append(job_title)
                    freseniusmedicalcare["Category"].append(category)
                    freseniusmedicalcare["URL"].append(job_url) 
                    freseniusmedicalcare["Location"].append(location)
                    # freseniusmedicalcare["Job Description"].append(job_desc)python 

                except Exception as e:
                    print(f"❌ Error processing job card: {e}")
                    traceback.print_exc()

            # Pagination
            
            try:
                wait = WebDriverWait(driver, 10)
        # Wait for and click next button if available
                next_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[contains(@class,'page-link-next') and not(@aria-disabled='true')]")))
                driver.execute_script("arguments[0].scrollIntoView(true);", next_button)
                time.sleep(1)
                next_button.click()
                time.sleep(3)  # Allow new content to load
            except:
                print("Reached the last page or no next button.")
                break
    except Exception as e:
        print("🚨 Fatal error occurred!")
        traceback.print_exc()
    finally:
        driver.quit()
        print("🛑 Browser closed")

if __name__ == "__main__":
    get_all_jobs()
    pd.DataFrame(freseniusmedicalcare).to_csv(CSV_FILE, index=False, encoding='utf-8')
    print(f"✅ Data saved to {CSV_FILE}")

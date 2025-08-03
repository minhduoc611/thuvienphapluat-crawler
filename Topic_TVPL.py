from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException
import pandas as pd
import time
import sys

def create_safe_driver():
    try:
        chrome_options = Options()
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        driver = webdriver.Chrome(options=chrome_options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        print("Driver đã được tạo thành công!")
        return driver
        
    except Exception as e:
        print(f"Lỗi tạo driver: {e}")
        return None

def wait_for_element(driver, by, value, timeout=10):
    try:
        element = WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located((by, value))
        )
        return element
    except TimeoutException:
        print(f"Timeout: Không tìm thấy element {value}")
        return None

def crawl_topics():
    driver = None
    
    try:
        driver = create_safe_driver()
        if not driver:
            return None
        
        print("Đang mở trang...")
        driver.get("https://thuvienphapluat.vn/hoi-dap-phap-luat")
        print("Đã mở trang")
        time.sleep(3)
        
        print("Đang click vào menu chủ đề...")
        menu_element = wait_for_element(driver, By.ID, "chudeplnoibat_id")
        if not menu_element:
            print("Không tìm thấy menu chủ đề")
            return None
        
        menu_element.click()
        print("Đã click vào menu")
        time.sleep(2)
        
        selectors = [
            "body > div:nth-child(7) > div.wap-navigation.container_menutop.container > div.menu-chudenoibat.open-menu-chudenoibat > div > div > ul",
            ".menu-chudenoibat.open-menu-chudenoibat ul",
            ".open-menu-chudenoibat ul",
            "div.menu-chudenoibat ul",
            "[class*='menu-chudenoibat'] ul"
        ]
        
        ul_element = None
        for selector in selectors:
            try:
                ul_element = driver.find_element(By.CSS_SELECTOR, selector)
                print(f"Tìm thấy ul element với selector: {selector}")
                break
            except NoSuchElementException:
                continue
        
        if not ul_element:
            print("Không tìm thấy danh sách chủ đề")
            page_source = driver.page_source
            print("HTML hiện tại:")
            print(page_source[:2000])
            return None
        
        print("Đang thu thập danh sách chủ đề...")
        li_elements = ul_element.find_elements(By.TAG_NAME, "li")
        
        topics = []
        for i, li in enumerate(li_elements):
            try:
                a_tag = li.find_element(By.TAG_NAME, "a")
                title = a_tag.text.strip()
                link = a_tag.get_attribute('href')
                
                if title and link:
                    topics.append({
                        'title': title,
                        'link': link,
                        'slug': link.split('/')[-1] if link else ''
                    })
                    print(f"  {i+1}. {title}")
            except Exception as e:
                print(f"Lỗi khi xử lý item {i+1}: {e}")
                continue
        
        print(f"\nTìm thấy {len(topics)} chủ đề")
        return topics
        
    except Exception as e:
        print(f"Lỗi trong quá trình crawl: {e}")
        return None
        
    finally:
        if driver:
            try:
                driver.quit()
                print("Đã đóng driver")
            except:
                pass

def save_to_files(topics, base_filename="Topic"):
    if not topics:
        print("Không có dữ liệu để lưu")
        return
    
    df = pd.DataFrame(topics)
    
    try:
        excel_file = f"{base_filename}.xlsx"
        df.to_excel(excel_file, index=False, engine='openpyxl')
        print(f"Đã lưu Excel: {excel_file}")
        
        json_file = f"{base_filename}.json"
        df.to_json(json_file, orient='records', force_ascii=False, indent=2)
        print(f"Đã lưu JSON: {json_file}")
        
        print("\nDữ liệu đã crawl:")
        print(df.to_string(index=False))
        
        return df
        
    except Exception as e:
        print(f"Lỗi khi lưu file: {e}")
        return None

def main():
    print("Bắt đầu crawl danh sách chủ đề từ thuvienphapluat.vn")
    print("=" * 60)
    
    topics = crawl_topics()
    
    if topics:
        df = save_to_files(topics)
        
        if df is not None:
            print("\nCrawl hoàn thành thành công!")
            print(f"Tổng số chủ đề: {len(topics)}")
        else:
            print("Có lỗi khi lưu file")
    else:
        print("Crawl thất bại!")
        sys.exit(1)

if __name__ == "__main__":
    main()
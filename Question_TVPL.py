from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import json
import pandas as pd
import os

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

def save_data(all_articles, filename_prefix="Cauhoi"):
    try:
        json_filename = f"{filename_prefix}.json"
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(all_articles, f, ensure_ascii=False, indent=2)
        print(f"Đã lưu: {json_filename} ({len(all_articles)} articles)")
        
        excel_filename = f"{filename_prefix}.xlsx"
        df = pd.DataFrame(all_articles)
        df.to_excel(excel_filename, index=False, engine='openpyxl')
        print(f"Đã lưu: {excel_filename}")
        
        return True
    except Exception as e:
        print(f"Lỗi lưu file: {e}")
        return False

def load_existing_data(filename_prefix="Cauhoi"):
    json_filename = f"{filename_prefix}.json"
    if os.path.exists(json_filename):
        try:
            with open(json_filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            print(f"Đã tải {len(data)} articles từ file hiện có")
            return data
        except Exception as e:
            print(f"Lỗi khi đọc file hiện có: {e}")
            return []
    else:
        print("Không tìm thấy file hiện có, bắt đầu mới")
        return []

def load_topics(filename="topic.json"):
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            topics = json.load(f)
        print(f"Đã tải {len(topics)} topics từ {filename}")
        return topics
    except Exception as e:
        print(f"Lỗi khi đọc file topics: {e}")
        return []

def crawl_articles_from_page(driver, topic, current_page):
    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "news-card"))
        )
    except:
        print("Không tìm thấy articles trên trang này")
        return []
    
    articles = driver.find_elements(By.CLASS_NAME, "news-card")
    
    if len(articles) == 0:
        print("Không có articles nào")
        return []
        
    print(f"Tìm thấy {len(articles)} articles")
    
    page_articles = []
    
    for i, article in enumerate(articles):
        article_number = i + 1
        print(f"\nArticle {article_number}:")
        
        article_data = {
            'topic': topic['title'],
            'question': '',
            'url': '',
            'keyword': '',
            'page': current_page
        }
        
        try:
            question = article.find_element(By.CSS_SELECTOR, ".title-link .h6").text
            article_data['question'] = question
            print(f"Câu hỏi: {question}")
        except:
            print("Không tìm thấy câu hỏi")
        
        try:
            url = article.find_element(By.CLASS_NAME, "title-link").get_attribute("href")
            article_data['url'] = url
            print(f"URL: {url}")
        except:
            print("Không tìm thấy URL")
        
        try:
            keyword = article.find_element(By.CSS_SELECTOR, ".keyword .sub-item-head-keyword span").text
            article_data['keyword'] = keyword
            print(f"Keyword: {keyword}")
        except:
            print("Không tìm thấy keyword")
        
        print(f"Topic: {topic['title']}")
        print("." * 40)
        
        page_articles.append(article_data)
    
    return page_articles

def navigate_to_next_page(driver, current_page):
    try:
        pagination = driver.find_element(By.CLASS_NAME, "pagination")
        
        next_page = None
        page_items = pagination.find_elements(By.CLASS_NAME, "page-item")
        
        for item in page_items:
            if "active" in item.get_attribute("class") or "disabled" in item.get_attribute("class"):
                continue
            
            try:
                link = item.find_element(By.CLASS_NAME, "page-link")
                page_text = link.text.strip()
                
                if page_text.isdigit() and int(page_text) == current_page + 1:
                    next_page = link
                    break
                    
                if "chevron-bar-right" in link.get_attribute("innerHTML"):
                    next_page = link
                    break
                    
            except:
                continue
        
        if next_page:
            print(f"\nChuyển sang trang {current_page + 1}...")
            next_page.click()
            time.sleep(3)
            return True
        else:
            print(f"\nĐã đến trang cuối cùng của topic này!")
            return False
            
    except Exception as e:
        print(f"Không tìm thấy pagination: {e}")
        return False

def crawl_topic(topic, topic_index, total_topics, all_articles):
    print(f"\n{'='*80}")
    print(f"TOPIC {topic_index}/{total_topics}: {topic['title']}")
    print(f"URL: {topic['link']}")
    print(f"{'='*80}")
    
    driver = None
    try:
        driver = create_safe_driver()
        if not driver:
            return 0
            
        driver.get(topic['link'])
        
        current_page = 1
        topic_total_articles = 0
        
        while True:
            print(f"\n{'-'*60}")
            print(f"Topic: {topic['title']} - TRANG {current_page}")
            print(f"{'-'*60}")
            
            page_articles = crawl_articles_from_page(driver, topic, current_page)
            
            if not page_articles:
                if current_page == 1:
                    print("Không tìm thấy articles trên trang này, chuyển topic tiếp theo")
                break
            
            all_articles.extend(page_articles)
            topic_total_articles += len(page_articles)
            
            print(f"\nLưu dữ liệu sau trang {current_page}...")
            save_data(all_articles)
            
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            
            if not navigate_to_next_page(driver, current_page):
                break
                
            current_page += 1
        
        print(f"\nHoàn thành topic '{topic['title']}': {topic_total_articles} articles từ {current_page} trang")
        return topic_total_articles
        
    except Exception as e:
        print(f"Lỗi khi crawl topic '{topic['title']}': {e}")
        return []
    finally:
        if driver:
            driver.quit()

def main():
    topics = load_topics()
    if not topics:
        print("Không thể tải danh sách topics")
        return
    
    all_articles = load_existing_data()
    total_articles_all_topics = len(all_articles)
    
    print(f"Bắt đầu crawl {len(topics)} topics...")
    
    for topic_index, topic in enumerate(topics, 1):
        topic_articles_count = crawl_topic(topic, topic_index, len(topics), all_articles)
        total_articles_all_topics += topic_articles_count
    
    print(f"\n{'='*80}")
    print(f"HOÀN THÀNH TẤT CẢ!")
    print(f"Đã crawl {len(topics)} topics")
    print(f"Tổng cộng: {len(all_articles)} articles")
    print(f"{'='*80}")
    
    print("\nLưu file cuối cùng...")
    save_data(all_articles)
    
    print(f"\nThống kê:")
    print(f"- Tổng số articles: {len(all_articles)}")
    print(f"- Số topics: {len(topics)}")
    
    if len(all_articles) > 0:
        df = pd.DataFrame(all_articles)
        topic_stats = df.groupby('topic').size().sort_values(ascending=False)
        print(f"\nSố articles theo topic:")
        for topic_name, count in topic_stats.items():
            print(f"- {topic_name}: {count} articles")
    
    print(f"\nFiles đã được xuất:")
    print(f"- Cauhoi.json")
    print(f"- Cauhoi.xlsx")

if __name__ == "__main__":
    main()
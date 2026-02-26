import threading
import time
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import csv
from bs4 import BeautifulSoup
import string

thread_local = threading.local()

retry_srategy = Retry(
    total=5,
    connect=5,
    read=5,
    backoff_factor=1,
    status_forcelist=[429,500,502,503,504],
    allowed_methods=["HEAD", "GET", "OPTIONS"]
)
session = requests.Session()

adapter = HTTPAdapter(max_retries=retry_srategy)

session.mount("https://", adapter)
session.mount("http://", adapter)

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
}



def main():
    try:
        links = []
        threads = []
        print("enter 'exit' if all links have been entered")
        while True:
            q = input("category or product: ")
            if q == "exit":
                break
            url = add_hyphen(q)
            links.append(url)

        for link in links:
            t = threading.Thread(target=process_link, args=(link,))
            threads.append(t)

        
        for t in threads:
            t.start()

        for t in threads:
            t.join()
        # with open('jumiaURL.csv', 'a') as csvfile:
        #     fieldNames = ['URL']
        #     writer = csv.DictWriter(csvfile, fieldnames= fieldNames)
        #     writer.writeheader()
        #     writer.writerow()
    except Exception as e:
        thread_local.error = e


def process_link(link):
    categories = [
        "mlp-appliances", 
        "phones-tablets", 
        "health-beauty",
        "electronics",
        "category-fashion-by-jumia",
        "groceries",
        "computing",
        "baby-products",
        "videos-games",
        "musical-instruments",
        "toys-games",
        "automobile",
        "sporting-goods",
        "home-office"
    ]

    handlers = {
        categories[0]: appliances,
        categories[1]: phones,
        categories[2]: health,
        categories[3]: electronics,
        categories[4]: fashion,
        categories[5]: groceries,
        categories[6]: computing,
        categories[7]: baby,
        categories[8]: videos_game,
        categories[9]: musical,
        categories[10]: toys_games,
        categories[11]: automobile,
        categories[12]: sporting_goods,
        categories[13]: home_office,
    }

    if link in categories:
        handlers[link]()
    else:
        single_category(link)

    
    # page = get("https://www.jumia.com.ng/" + url)
    # if page.status_code == 200:
    #     soup = BeautifulSoup(page.content, 'html.parser')
    #     # print(soup)
    #     names = soup.find_all('div', class_="name", limit=5)
    #     for name in names:
    #     print(name.get_text())
    # else:
    #     print(f"error")



def add_hyphen(s):
    return s.replace(" ", "-")

def single_category(url):
    page = session.get("https://www.jumia.com.ng/" + url, headers=headers, timeout=10)
    if page.status_code == 200:
        soup = BeautifulSoup(page.content, 'html.parser')
        sub_pages_link = soup.find_all('a', class_='pg')
        sub_page_link = sub_pages_link[len(sub_pages_link) - 1].get('href')
        last_page_string_list = sub_page_link.split("=")
        last_page_string = last_page_string_list[1]
        last_page = int(last_page_string[:2])

        category = f"{url}.csv"

        for _ in range(last_page):
            time.sleep(2)
            _page = session.get(f"https://www.jumia.com.ng/{url}?page={_ + 1}#catalog-listing", headers=headers, timeout=10)
            if _page.status_code == 200:
                _soup = BeautifulSoup(_page.content, 'html.parser')
                product_div = _soup.find_all('div', class_='info')
                with open(category, 'a', newline="", encoding="utf-8") as csvfile:
                    fieldNames = ['category','name','price']
                    writer = csv.DictWriter(csvfile, fieldnames= fieldNames)
                    # writer.writeheader()
                    for div in product_div:
                        product_name = div.find('h3', class_='name').get_text()
                        product_price = div.find('div', class_='prc').get_text()
                        product_price.replace("₦", "")
                        writer.writerow({"category": url, "name": product_name, "price": product_price})
            else:
                print(f"error {threading.get_ident()} is not able to process the {url}")
    else:
          print(f"error {threading.get_ident()} is not able to process the {url}")

def category(sub_categories, category):

    for sub in sub_categories:
        page = session.get("https://www.jumia.com.ng/" + sub, headers=headers, timeout=10)
        if page.status_code == 200:
            soup = BeautifulSoup(page.content, 'html.parser')
            sub_pages_link = soup.find_all('a', class_='pg')
            sub_page_link = sub_pages_link[len(sub_pages_link) - 1].get('href')
            last_page_string_list = sub_page_link.split("=")
            last_page_string = last_page_string_list[1]
            last_page = int(last_page_string[:2])

            for _ in range(last_page):
                _page = session.get(f"https://www.jumia.com.ng/{sub}?page={_ + 1}#catalog-listing", headers=headers, timeout=10)
                if _page.status_code == 200:
                    _soup = BeautifulSoup(_page.content, 'html.parser')
                    product_div = _soup.find_all('div', class_='info')
                    with open(category, 'a', newline="", encoding="utf-8") as csvfile:
                        fieldNames = ['category','name','price']
                        writer = csv.DictWriter(csvfile, fieldnames= fieldNames)
                        # writer.writeheader()
                        for div in product_div:
                            product_name = div.find('h3', class_='name').get_text()
                            product_price = div.find('div', class_='prc').get_text()
                            product_price.replace("₦", "")
                            writer.writerow({"category": sub, "name": product_name, "price": product_price})
                else:
                    print(f"error {threading.get_ident()} is not able to process the {url}")
        else:
            print(f"error {threading.get_ident()} is not able to process the {url}")

def appliances():
        sub_categories = ["kitchen-dinning-small-appliances", "home-improvement-appliances", "home-office-appliances"]
        category(sub_categories, "appliances.csv")


def phones():
    sub_categories = ["mobile-phones", "tablets", "mobile-accessories", "smartphones"]
    category(sub_categories, "phones-tablets.csv")


def health():
    sub_categories = ["womens-make-up", "personal-care-d", "fragrances-allgenders", "hair-care-d", "personal-oral-care", "health-care", "sp-supplement-disclaimer"]
    category(sub_categories, "health-beauty.csv")

def electronics():
    sub_categories = ["electronic-television-video", "cameras", "home-audio-electronics", "generators-portable-power"]
    category(sub_categories, "electronics.csv")

def fashion():
    sub_categories = ["womens-fashion", "kids-fashion", "mens-fashion", "category-fashion-by-jumia", "watches-sunglasses", ""]
    category(sub_categories, "fashion.csv")

def groceries():
    sub_categories = ["food-cupboard-supplies", "beverages", "household-cleaning", "beers-wine-spirits", "baby-products"]
    category(sub_categories, "supermarket.csv")

def computing():
    sub_categories = ["computer-accessories", "computer-data-storage", "printers", "computing-accessories"]
    category(sub_categories, "computing.csv")

def baby():
    sub_categories = ["kiddies-accessories", "baby-diaper", "baby-toddler-toys", "baby-bathing-skin-care", "baby-feeding-products", "baby-gear-products"]
    category(sub_categories, "baby-products.csv")

def videos_game():
    sub_categories = ["playstation-games", "xbox-games", "nintendo-gaming"]
    category(sub_categories, "video-games")

def musical():
    sub_categories = ["musical-instruments", "studio-recording-equipment", "electronic-music-dj-karaoke", "musical-amplifiers-effects"]
    category(sub_categories, "musical-instrument.csv")

def toys_games():
    single_category("toy-games")

def automobile():
    single_category("automobile")

def sporting_goods():
    single_category( "sporting-goods")


def home_office():
    sub_categories = ["home-kitchen", "office-products", "home-furniture", "patio-lawn-garden"]
    category(sub_categories, "home-office.csv")

if __name__ == "__main__":
    main()
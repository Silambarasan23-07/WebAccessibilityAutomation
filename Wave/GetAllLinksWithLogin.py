import requests
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup
import argparse
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
from pandas import ExcelWriter
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Initialize the set of links (unique links)
internal_urls = set()
external_urls = set()
total_urls_visited = 0

def ensure_valid_url(url):

    #Ensure the URL has the correct scheme (http/https).

    parsed_url = urlparse(url)
    if not parsed_url.scheme:
        # If no scheme, add 'http://' by default
        return "http://" + url
    return url

def is_valid(url):

    #Checks whether `url` is a valid URL.

    parsed = urlparse(url)
    return bool(parsed.netloc) and bool(parsed.scheme)

def get_all_website_links(driver, url):

    #Returns all URLs that are found on `url` in which it belongs to the same website.

    # All URLs of `url`
    urls = set()
    # Domain name of the URL without the protocol
    domain_name = urlparse(url).netloc
    driver.get(url)
    page = driver.execute_script("return document.documentElement.outerHTML")
    soup = BeautifulSoup(page, "html.parser")

    for a_tag in soup.find_all(['a', 'link']):
        href = a_tag.attrs.get("href")
        if href == "" or href is None:
            # Empty href
            continue
        href = urljoin(url, href)
        parsed_href = urlparse(href)
        # Remove URL GET parameters, URL fragments, etc.
        href = parsed_href.scheme + "://" + parsed_href.netloc + parsed_href.path
        if not is_valid(href):
            # Not a valid URL
            continue
        if href in internal_urls:
            # Already in the set
            continue
        if domain_name not in href:
            # External link
            if href not in external_urls:
                print("External URL:", href)
                external_urls.add(href)
            continue
        print("Internal URL:", href)
        urls.add(href)
        internal_urls.add(href)
    return urls

def crawl(driver, url, max_urls):

    #Crawls a web page and extracts all links.
    #You'll find all links in `external_urls` and `internal_urls` global set variables.

    global total_urls_visited
    total_urls_visited += 1
    links = get_all_website_links(driver, url)
    for link in links:
        if total_urls_visited > max_urls:
            break
        crawl(driver, link, max_urls=max_urls)

def click_element(driver, xpath):

    #Safely clicks an element using WebDriverWait and JavaScript as a fallback.

    try:
        # Wait for the button to be clickable
        button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, xpath))
        )
        button.click()
    except Exception as e:
        print(f"Click intercepted or failed. Trying JavaScript click: {e}")
        # Use JavaScript to click the button if normal click fails
        button = driver.find_element(By.XPATH, xpath)
        driver.execute_script("arguments[0].click();", button)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Link Extractor Tool with Python")
    parser.add_argument("url", help="The URL to extract links from.")
    parser.add_argument("-m", "--max-urls", help="Number of max URLs to crawl, default is 30.", default=30, type=int)

    args = parser.parse_args()
    argUrl = ensure_valid_url(args.url)
    max_urls = args.max_urls

    options = webdriver.ChromeOptions()
    options.add_argument('--ignore-certificate-errors')
    options.add_argument('--ignore-ssl-errors')
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    driver.maximize_window()
    driver.get(argUrl)
    driver.implicitly_wait(10)

    creds_DF = pd.read_excel("Input/LoginCred.xlsx")

    if str(creds_DF['Login Type'][0]) == 'Three' or str(creds_DF['Login Type'][0]) == 'Four':
        click_element(driver, str(creds_DF['Object'][4]))  # Clicking specific login button

    driver.find_element(By.XPATH, str(creds_DF['Object'][0])).send_keys(str(creds_DF['Input'][0]))

    if str(creds_DF['Login Type'][0]) == 'Two' or str(creds_DF['Login Type'][0]) == 'Four':
        click_element(driver, str(creds_DF['Object'][3]))  # Clicking another button if applicable

    driver.find_element(By.XPATH, str(creds_DF['Object'][1])).send_keys(str(creds_DF['Input'][1]))

    time.sleep(2)

    # Using the safe click function for the final button
    click_element(driver, str(creds_DF['Object'][2]))

    time.sleep(5)

    url = driver.current_url

    # Crawling the website
    crawl(driver, url, max_urls=max_urls)

    print("[+] Total Internal links:", len(internal_urls))
    print("[+] Total External links:", len(external_urls))
    print("[+] Total URLs:", len(external_urls) + len(internal_urls))

    #driver.close()
    domain_name = urlparse(url).netloc

    urlsList = []
    for internal_link in internal_urls:
        if not any(ext in internal_link for ext in
                   ['.js', '.php', '.xml', '.css', '.png', '.jpg', '.gif', '.ico', '.pdf', '.svg']):
            urlsList.append(internal_link.strip())

    allLinksDF = pd.DataFrame()
    allLinksDF["URLs"] = urlsList

    with ExcelWriter("Input/GetAllLinksWithLogin.xlsx") as writer:
        allLinksDF.to_excel(writer, 'Links', index=False)
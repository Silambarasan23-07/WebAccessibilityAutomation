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

# initialize the set of links (unique links)
from selenium.webdriver.common.by import By

internal_urls = set()
external_urls = set()

total_urls_visited = 0


def is_valid(url):
    """
    Checks whether `url` is a valid URL.
    """
    parsed = urlparse(url)
    return bool(parsed.netloc) and bool(parsed.scheme)


def get_all_website_links(driver,url):
    """
    Returns all URLs that is found on `url` in which it belongs to the same website
    """
    # all URLs of `url`
    urls = set()
    # domain name of the URL without the protocol
    domain_name = urlparse(url).netloc
    driver.get(url)
    page = driver.execute_script("return document.documentElement.outerHTML")
    soup = BeautifulSoup(page, "html.parser")
    #soup = BeautifulSoup(requests.get(url).content, "html.parser")
    for a_tag in soup.find_all(['a', 'link']):
        href = a_tag.attrs.get("href")
        if href == "" or href is None:
            # href empty tag
            continue
        # join the URL if it's relative (not absolute link)
        href = urljoin(url, href)
        parsed_href = urlparse(href)
        # remove URL GET parameters, URL fragments, etc.
        href = parsed_href.scheme + "://" + parsed_href.netloc + parsed_href.path
        if not is_valid(href):
            # not a valid URL
            continue
        if href in internal_urls:
            # already in the set
            continue
        if domain_name not in href:
            # external link
            if href not in external_urls:
                print("External urls")
                external_urls.add(href)
            continue
        print(href)
        urls.add(href)
        internal_urls.add(href)
    return urls


def crawl(driver,url, max_urls):
    """
    Crawls a web page and extracts all links.
    You'll find all links in `external_urls` and `internal_urls` global set variables.
    params:
        max_urls (int): number of max urls to crawl, default is 30.
    """
    global total_urls_visited
    total_urls_visited += 1
    links = get_all_website_links(driver,url)
    for link in links:
        if total_urls_visited > max_urls:
            break
        crawl(driver,link, max_urls=max_urls)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Link Extractor Tool with Python")
    parser.add_argument("url", help="The URL to extract links from.")
    parser.add_argument("-m", "--max-urls", help="Number of max URLs to crawl, default is 30.", default=30, type=int)

    args = parser.parse_args()
    argUrl = args.url
    max_urls = args.max_urls
    #argUrl="https://matgenics.sharepoint.com/sites/spfxuat"
    options = webdriver.ChromeOptions()
    options.add_argument('--ignore-certificate-errors')
    options.add_argument('--ignore-ssl-errors')
    driver = webdriver.Chrome(options=options)
    driver.maximize_window()
    driver.get(argUrl)
    driver.implicitly_wait(10)
    creds_DF = pd.read_excel("Input\LoginCred.xlsx")
    if str(creds_DF['Login Type'][0]) == 'Three' or str(creds_DF['Login Type'][0]) == 'Four':
        driver.find_element(By.XPATH,str(creds_DF['Object'][4])).click()
    driver.find_element(By.XPATH,str(creds_DF['Object'][0])).send_keys(str(creds_DF['Input'][0]))
    if str(creds_DF['Login Type'][0]) == 'Two' or str(creds_DF['Login Type'][0]) == 'Four':
        driver.find_element(By.XPATH,str(creds_DF['Object'][3])).click()
    driver.find_element(By.XPATH,str(creds_DF['Object'][1])).send_keys(str(creds_DF['Input'][1]))
    time.sleep(2)
    driver.find_element(By.XPATH,str(creds_DF['Object'][2])).click()
    time.sleep(5)
    driver.find_element(By.XPATH, "//h4[@style='text-align: center;' and text()='Test']").click()  # Temp
    time.sleep(50)  # Temp
    #driver.find_element(By.ID,"idSIButton9").click() #Temp
    #time.sleep(5) #Temp
    url=driver.current_url

    crawl(driver,url, max_urls=max_urls)

    print("[+] Total Internal links:", len(internal_urls))
    print("[+] Total External links:", len(external_urls))
    print("[+] Total URLs:", len(external_urls) + len(internal_urls))
    driver.close()
    domain_name = urlparse(url).netloc

    urlsList = []
    for internal_link in internal_urls:
        if '.js' not in internal_link.strip() and '.php' not in internal_link.strip() and '.xml' not in internal_link.strip() and '.css' not in internal_link.strip() and '.png' not in internal_link.strip() and '.jpg' not in internal_link.strip() and '.gif' not in internal_link.strip() and '.ico' not in internal_link.strip() and '.pdf' not in internal_link.strip() and '.svg' not in internal_link.strip():
            urlsList.append(internal_link.strip())

    allLinksDF = pd.DataFrame()
    allLinksDF["URLs"]=urlsList
    writer = ExcelWriter("Input\GetAllLinksWithLogin.xlsx")
    allLinksDF.to_excel(writer, 'Links', index=False)
    writer.close()
    # save the internal links to a file
    '''with open(f"{domain_name}_internal_links.txt", "w") as f:
        for internal_link in internal_urls:
            print(internal_link.strip(), file=f)

    # save the external links to a file
    with open(f"{domain_name}_external_links.txt", "w") as f:
        for external_link in external_urls:
            print(external_link.strip(), file=f)'''
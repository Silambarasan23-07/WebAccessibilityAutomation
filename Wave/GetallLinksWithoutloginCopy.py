import requests
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup
from bs4.element import Comment
import argparse
import pandas as pd
from pandas import ExcelWriter
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By

# initialize the set of links (unique links)
internal_urls = set()
external_urls = set()

total_urls_visited = 0

global driver


def is_valid(url):
    """
    Checks whether `url` is a valid URL.
    """
    parsed = urlparse(url)
    return bool(parsed.netloc) and bool(parsed.scheme)

def tag_visible(element):
    if element.parent.name in ['style', 'script', 'head', 'title', 'meta', '[document]']:
        return False
    if isinstance(element, Comment):
        return False
    return True

def get_all_website_links(url):
    """
    Returns all URLs that is found on `url` in which it belongs to the same website
    """
    # all URLs of `url`
    urls = set()
    # domain name of the URL without the protocol
    domain_name = urlparse(url).netloc
    '''headers = {
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/88.0.4324.182 Safari/537.36"}
    soup = BeautifulSoup(requests.get(url,headers=headers).content, "lxml")'''
    driver.get(url)
    time.sleep(10)
    soup = BeautifulSoup(driver.page_source, 'html.parser')
    texts = soup.findAll(text=True)
    visible_texts = filter(tag_visible, texts)
    visible_text=u" ".join(t.strip() for t in visible_texts)
    #print(visible_text)
    words=visible_text.split()
    #print(words)
    for word in words:
        if '@' in word:
            print(word)
    #print(type(visible_text))
    for a_tag in soup.find_all(['a', 'link']):
        href = a_tag.attrs.get("href")
        if href == "" or href is None:
            # href empty tag
            continue
        # join the URL if it's relative (not absolute link)
        #href = urljoin(url, href)
        parsed_href = urlparse(href)
        #print('parsed_href.scheme '+parsed_href.scheme)
        #print('parsed_href.netloc '+parsed_href.netloc)
        #print('parsed_href.path '+parsed_href.path)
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
                external_urls.add(href)
            continue
        urls.add(href)
        internal_urls.add(href)
    #except:
    #   print("Invalid URL")
    return urls


def crawl(url, max_urls):
    """
    Crawls a web page and extracts all links.
    You'll find all links in `external_urls` and `internal_urls` global set variables.
    params:
        max_urls (int): number of max urls to crawl, default is 30.
    """
    global total_urls_visited
    total_urls_visited += 1
    print("Total urls visited "+str(total_urls_visited))
    links = get_all_website_links(url)
    for link in links:
        if total_urls_visited > max_urls:
            break
        crawl(link, max_urls=max_urls)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Link Extractor Tool with Python")
    #parser.add_argument("url", help="The URL to extract links from.")
    parser.add_argument("-m", "--max-urls", help="Number of max URLs to crawl, default is 30.", default=30, type=int)

    args = parser.parse_args()
    #url = args.url
    max_urls = args.max_urls
    url="https://pinnacleoutlook.com/contact.html"
    #max_urls=100
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    driver.implicitly_wait(10)
    crawl(url, max_urls=max_urls)

    print("[+] Total Internal links:", len(internal_urls))
    print("[+] Total External links:", len(external_urls))
    print("[+] Total URLs:", len(external_urls) + len(internal_urls))

    domain_name = urlparse(url).netloc

    # save the internal links to a file
    #with open(f"{domain_name}_internal_links.txt", "w") as f:
    urlsList=[]
    for internal_link in internal_urls:
        if '.js' not in internal_link.strip() and '.php' not in internal_link.strip() and '.xml' not in internal_link.strip() and '.css' not in internal_link.strip() and '.png' not in internal_link.strip() and '.jpg' not in internal_link.strip() and '.gif' not in internal_link.strip() and '.ico' not in internal_link.strip() and '.pdf' not in internal_link.strip() and '.svg' not in internal_link.strip() and '.vcf' not in internal_link.strip():
            urlsList.append(internal_link.strip())

    driver.quit()
    allLinksDF = pd.DataFrame()
    allLinksDF["URLs"]=urlsList
    writer = ExcelWriter("Input\GetAllLinksWithoutLogin.xlsx")
    allLinksDF.to_excel(writer, 'Links', index=False)
    writer.save()
    # save the external links to a file
    '''with open(f"{domain_name}_external_links.txt", "w") as f:
        for external_link in external_urls:
            print(external_link.strip(), file=f)'''
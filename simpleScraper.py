import requests
from bs4 import BeautifulSoup
import sys

from playwrightScraper import extract_headlines


def my_simpleScraper():
    pageRoutes = ['/','/find','/dogcare','/catcare','/login','/contact']
    for page in pageRoutes:
        url = f"http://localhost:3000{page}"
        response = requests.get(url)
    
        # Print the status code with the URL
        print(f"GET {url} -> Status: {response.status_code}")
    
        # If the response is OK (status 200), parse and print <h2> tags
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, "html.parser")
            allSection = soup.find_all('h2')
            for section in allSection:
                print(section)
        else:
            print("No content parsed due to non-200 response.")

def yahoo_news():
    """Front page headlines only, without opening a browser."""
    url = "https://ca.finance.yahoo.com/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/136.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.5",
    }
    response = requests.get(url, headers=headers, timeout=20)
    print(f"GET {url} -> Status: {response.status_code}")
    response.raise_for_status()

    headlines = extract_headlines(BeautifulSoup(response.text, "html.parser"))
    for i, item in enumerate(headlines, 1):
        print(f"{i}. {item['NEWS']}\n   {item['LINK']}")
    return headlines


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if not yahoo_news():
        sys.exit("No headlines found: the page layout may have changed.")


if __name__ == '__main__':
    main()

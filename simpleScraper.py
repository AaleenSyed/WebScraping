import requests
from bs4 import BeautifulSoup
import time
import random
import pandas as pd
from fake_useragent import UserAgent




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
    #https://ca.finance.yahoo.com/ link for main finance news page
    
    ua = UserAgent()
    pageRoutes = ['']
    headlines = []
    links=[]
    headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/114.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Referer": "https://www.google.com/",
    "DNT": "1",
    "Upgrade-Insecure-Requests": "1"
}

    for page in pageRoutes:
        

        
        url = f"https://ca.finance.yahoo.com/{page}"
        response = requests.get(url, headers=headers)
        print(f"GET {url} -> Status: {response.status_code}")
        #print(response.text[:2000])

        #print(requests.get("https://httpbin.org/headers", headers=headers).json())
        #If the response is OK(status 200),
        if response.status_code==200:
            soup = BeautifulSoup(response.text,"html.parser")
            print(soup)
            #allSection = soup.find_all('h3')
            allSection = soup.select('h3[class^="clamp"]')
            #print(allSection)
            for section in allSection:
                #print(section)
                headlines.append(section.text.strip())
                #print(section.text.strip())
                a_tag = section.find('a')
                #print(a_tag)
                if a_tag and 'href' in a_tag.attrs:
                    links.append(a_tag['href'])
                else:
                    links.append(None)

                
        else:
            print(f"No content error: {response.status_code}")



def main():
    yahoo_news()


if __name__ == '__main__':
    main()

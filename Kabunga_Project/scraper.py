import requests
from bs4 import BeautifulSoup
import datetime
import feedparser

def scrape_radio_okapi():
    url = "https://www.radiookapi.net/mot-cle/enseignement-superieur-et-universitaire"
    headers = {'User-Agent': 'Mozilla/5.0'}
    news_list = []
    try:
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        articles = soup.find_all('div', class_='views-row')
        for article in articles[:5]:
            title_tag = article.find('h2')
            if not title_tag: continue
            link_tag = title_tag.find('a')
            title = title_tag.get_text(strip=True)
            link = "https://www.radiookapi.net" + link_tag['href'] if link_tag else "#"
            summary_tag = article.find('div', class_='field-content')
            summary = summary_tag.get_text(strip=True) if summary_tag else ""
            date_tag = article.find('span', class_='date-display-single')
            date = date_tag.get_text(strip=True) if date_tag else datetime.datetime.now().strftime("%d/%m/%Y")
            news_list.append({'title': title, 'link': link, 'summary': summary, 'date': date, 'source': 'Radio Okapi'})
    except Exception as e:
        print(f"Error Radio Okapi: {e}")
    return news_list


def scrape_radio_moto():
    url = "https://radiomoto.net/category/societe/education/"
    headers = {'User-Agent': 'Mozilla/5.0'}
    news_list = []
    try:
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')

        # Sélecteur plus large pour attraper plusieurs structures possibles
        articles = soup.select('div.post-title a, h2.entry-title a, h3 a')

        for a in articles[:5]:
            title = a.get_text(strip=True)
            link = a['href']
            news_list.append({
                'title': title,
                'link': link,
                'summary': title[:120] + "...",
                'date': 'Récent',
                'source': 'Radio Moto'
            })
    except Exception as e:
        print(f"Error Radio Moto: {e}")
    return news_list


def scrape_unesco():
    url = "https://www.unesco.org/en/articles?hub=343"
    headers = {'User-Agent': 'Mozilla/5.0'}
    news_list = []
    try:
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')

        # Sélecteur pour articles listés
        articles = soup.select('div.view-content article a, div.view-content .views-row a')

        for a in articles[:5]:
            title = a.get_text(strip=True)
            link = "https://www.unesco.org" + a['href'] if a['href'].startswith('/') else a['href']
            news_list.append({
                'title': title,
                'link': link,
                'summary': "Actualité UNESCO Education",
                'date': 'Récent',
                'source': 'UNESCO'
            })
    except Exception as e:
        print(f"Error UNESCO: {e}")
    return news_list


def scrape_erasmus():
    url = "https://erasmus-plus.ec.europa.eu/whats-new"
    headers = {'User-Agent': 'Mozilla/5.0'}
    news_list = []
    try:
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')

        # Sélecteur pour titres dans la section "News"
        articles = soup.select('main h2 a, main h3 a')

        for a in articles[:5]:
            title = a.get_text(strip=True)
            link = a['href']
            news_list.append({
                'title': title,
                'link': link,
                'summary': "Actualité Erasmus+",
                'date': 'Récent',
                'source': 'Erasmus+'
            })
    except Exception as e:
        print(f"Error Erasmus+: {e}")
    return news_list

# 📌 RSS de UNE.CD - Éducation 
def scrape_une_education_rss():
    news_list = []
    rss_url = "https://www.une.cd/rss/category/education"
    feed = feedparser.parse(rss_url)
    for entry in feed.entries[:5]:
        title = entry.title
        link = entry.link
        published = getattr(entry, 'published', datetime.datetime.now().strftime("%d/%m/%Y"))
        news_list.append({
            'title': title,
            'link': link,
            'date': published,
            'source': 'UNE.CD Éducation'
        })
    return news_list


def scrape_esu_news():
    all_news = []
    all_news.extend(scrape_radio_okapi())
    all_news.extend(scrape_radio_moto())
    all_news.extend(scrape_unesco())
    all_news.extend(scrape_erasmus())
    all_news.extend(scrape_une_education_rss())

    if not all_news:
        all_news = [{
            'title': "Alerte : Erreur de connexion aux sources de veille",
            'link': "#",
            'summary': "Impossible de récupérer les dernières actualités. Le système est en mode dégradé.",
            'date': datetime.datetime.now().strftime("%d/%m/%Y"),
            'source': 'Système de Secours'
        }]
    return all_news


if __name__ == "__main__":
    print("Démarrage de la veille stratégique multi-sources...")
    results = scrape_esu_news()
    for news in results:
        print(f"[{news['source']}] {news['title']}")

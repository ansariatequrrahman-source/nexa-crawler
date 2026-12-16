"""NEXA SEARCH crawler: Wikipedia seeds se pages, ingest par bhejo."""
import json
import random
import re
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

SERVER_INGEST_URL = "https://nexa-search-zeta.vercel.app/ingest"
SEED_URLS = [
    "https://en.wikipedia.org/wiki/Portal:Current_events",
    "https://en.wikipedia.org/wiki/Artificial_intelligence",
    "https://en.wikipedia.org/wiki/Machine_learning",
    "https://en.wikipedia.org/wiki/Quantum_computing",
    "https://en.wikipedia.org/wiki/Smartphone",
    "https://en.wikipedia.org/wiki/Android_(operating_system)",
    "https://en.wikipedia.org/wiki/Saudi_Arabia",
    "https://en.wikipedia.org/wiki/Saudi_Vision_2030",
    "https://en.wikipedia.org/wiki/Riyadh",
    "https://en.wikipedia.org/wiki/Mecca",
    "https://en.wikipedia.org/wiki/Medina",
    "https://en.wikipedia.org/wiki/Khafji",
    "https://en.wikipedia.org/wiki/India",
    "https://en.wikipedia.org/wiki/New_Delhi",
    "https://en.wikipedia.org/wiki/Mumbai",
    "https://en.wikipedia.org/wiki/Cricket",
    "https://en.wikipedia.org/wiki/FIFA_World_Cup",
    "https://en.wikipedia.org/wiki/Football",
    "https://en.wikipedia.org/wiki/Space_exploration",
    "https://en.wikipedia.org/wiki/Solar_System",
    "https://en.wikipedia.org/wiki/Internet",
    "https://en.wikipedia.org/wiki/Electric_vehicle",
    "https://en.wikipedia.org/wiki/Renewable_energy",
    "https://en.wikipedia.org/wiki/Medicine",
    "https://en.wikipedia.org/wiki/Economics",
    "https://en.wikipedia.org/wiki/History_of_the_world",
    "https://en.wikipedia.org/wiki/Islam",
    "https://en.wikipedia.org/wiki/Programming_language",
    "https://en.wikipedia.org/wiki/Python_(programming_language)",
    "https://en.wikipedia.org/wiki/Kotlin_(programming_language)",
    "https://en.wikipedia.org/wiki/Technology",
    "https://en.wikipedia.org/wiki/Pakistan",
    "https://en.wikipedia.org/wiki/Bollywood",
    "https://en.wikipedia.org/wiki/YouTube",
    "https://en.wikipedia.org/wiki/WhatsApp",
    "https://en.wikipedia.org/wiki/List_of_Indian_film_actors",
    "https://en.wikipedia.org/wiki/List_of_Indian_film_actresses",
    "https://en.wikipedia.org/wiki/Shah_Rukh_Khan",
    "https://en.wikipedia.org/wiki/Salman_Khan",
    "https://en.wikipedia.org/wiki/Aamir_Khan",
    "https://en.wikipedia.org/wiki/Amitabh_Bachchan",
    "https://en.wikipedia.org/wiki/Akshay_Kumar",
    "https://en.wikipedia.org/wiki/Deepika_Padukone",
    "https://en.wikipedia.org/wiki/Priyanka_Chopra",
    "https://en.wikipedia.org/wiki/Alia_Bhatt",
    "https://en.wikipedia.org/wiki/List_of_American_film_actresses",
    "https://en.wikipedia.org/wiki/List_of_American_television_actors",
    "https://en.wikipedia.org/wiki/Tom_Cruise",
    "https://en.wikipedia.org/wiki/Leonardo_DiCaprio",
    "https://en.wikipedia.org/wiki/Brad_Pitt",
    "https://en.wikipedia.org/wiki/Dwayne_Johnson",
    "https://en.wikipedia.org/wiki/Will_Smith",
    "https://en.wikipedia.org/wiki/Robert_Downey_Jr.",
    "https://en.wikipedia.org/wiki/Scarlett_Johansson",
    "https://en.wikipedia.org/wiki/Angelina_Jolie",
    "https://en.wikipedia.org/wiki/List_of_highest-grossing_Indian_films",
    "https://en.wikipedia.org/wiki/List_of_highest-grossing_films",
    "https://en.wikipedia.org/wiki/Lists_of_Bollywood_films",
    "https://en.wikipedia.org/wiki/Lists_of_American_films",
    "https://en.wikipedia.org/wiki/Academy_Award_for_Best_Picture",
    "https://en.wikipedia.org/wiki/Filmfare_Award_for_Best_Film",
    "https://en.wikipedia.org/wiki/List_of_sovereign_states",
    "https://en.wikipedia.org/wiki/List_of_national_capitals",
    "https://en.wikipedia.org/wiki/Member_states_of_the_United_Nations",
    "https://en.wikipedia.org/wiki/Time_100",
    "https://en.wikipedia.org/wiki/List_of_Nobel_laureates",
    "https://en.wikipedia.org/wiki/Forbes_list_of_the_World%27s_Most_Powerful_People",
    "https://en.wikipedia.org/wiki/List_of_heads_of_state_and_government",
    "https://en.wikipedia.org/wiki/Cristiano_Ronaldo",
    "https://en.wikipedia.org/wiki/Lionel_Messi",
    "https://en.wikipedia.org/wiki/Virat_Kohli",
    "https://en.wikipedia.org/wiki/Elon_Musk",
]
MAX_PAGES = 300


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "NexaBot/1.0"})
    html = urllib.request.urlopen(req, timeout=8).read().decode(
        "utf-8", errors="ignore")
    m = re.search(r"<title>(.*?)</title>", html, re.S)
    title = (re.sub(r"\s+", " ", m.group(1))
             .replace(" - Wikipedia", "").strip()) if m else url
    paras = [re.sub(r"<[^>]+>", " ", p)
             for p in re.findall(r"<p[^>]*>(.*?)</p>", html, re.S)]
    paras = [re.sub(r"\s+", " ", p).strip()
             for p in paras if len(p.strip()) > 60]
    snippet = paras[0][:200] if paras else title
    links = []
    # Body links API se (page HTML me links script me chhupe hote hain)
    try:
        title_q = urllib.parse.quote(
            url.rsplit("/wiki/", 1)[-1].replace("_", " "))
        api = ("https://en.wikipedia.org/w/api.php?action=query"
               "&format=json&formatversion=2&prop=links&plnamespace=0"
               "&pllimit=max&titles=" + title_q)
        req2 = urllib.request.Request(
            api, headers={"User-Agent": "NexaBot/1.0"})
        data = json.loads(urllib.request.urlopen(
            req2, timeout=8).read().decode("utf-8", "ignore"))
        for page in data.get("query", {}).get("pages", []):
            for link in page.get("links", []):
                t = link.get("title", "")
                if t and ":" not in t:
                    links.append("https://en.wikipedia.org/wiki/"
                                 + urllib.parse.quote(t.replace(" ", "_")))
    except Exception:
        pass
    return {"title": title, "url": url, "snippet": snippet}, links


def crawl_and_push():
    visited = set()
    queue = list(SEED_URLS)
    random.shuffle(queue)
    collected = []
    while queue and len(collected) < MAX_PAGES:
        batch = []
        while queue and len(batch) < 10 and len(collected) + len(batch) < MAX_PAGES:
            url = queue.pop(0)
            if url not in visited:
                visited.add(url)
                batch.append(url)
        if not batch:
            break
        with ThreadPoolExecutor(max_workers=10) as ex:
            futs = {ex.submit(fetch, u): u for u in batch}
            for fut in as_completed(futs):
                try:
                    item, links = fut.result()
                except Exception:
                    continue
                if item["title"] and item["snippet"]:
                    collected.append(item)
                random.shuffle(links)
                for link in links:
                    if link not in visited and len(queue) < 600:
                        queue.append(link)
    print(f"Crawled {len(collected)} pages")
    for i in range(0, len(collected), 40):
        chunk = collected[i:i + 40]
        data = json.dumps({"items": chunk}).encode("utf-8")
        req = urllib.request.Request(
            SERVER_INGEST_URL, data=data,
            headers={"Content-Type": "application/json"}, method="POST")
        try:
            res = urllib.request.urlopen(req, timeout=60)
            print(f"Ingest {i // 40 + 1}: {res.read().decode()[:100]}")
        except Exception as e:
            print(f"Ingest {i // 40 + 1} failed: {e}")


if __name__ == "__main__":
    crawl_and_push()

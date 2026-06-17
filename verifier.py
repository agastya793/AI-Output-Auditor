"""
Verification engine: fetches Wikipedia summaries and checks AI answers against them.
Uses fuzzy matching to handle partial/different phrasings.

When running locally, Wikipedia calls work fine.
The OFFLINE_CACHE below is used as a fallback (demo / sandboxed environments).
"""

import time
import requests
import rapidfuzz


WIKI_API = "https://en.wikipedia.org/api/rest_v1/page/summary/"
HEADERS = {"User-Agent": "AI-Auditor/1.0 (portfolio project; educational use)"}

# ── Offline cache (fallback when Wikipedia is unreachable) ───────────────────
# Keyed by search_query. Used automatically if the live API call fails.
OFFLINE_CACHE = {
    "Sachin Tendulkar": "Sachin Ramesh Tendulkar was born on 24 April 1973. He is an Indian cricketer widely regarded as one of the greatest batsmen in the history of cricket.",
    "2018 FIFA World Cup": "The 2018 FIFA World Cup final was played on 15 July 2018. France defeated Croatia 4–2 to win the tournament, claiming their second World Cup title.",
    "Roger Federer Grand Slam titles": "Roger Federer won 20 Grand Slam singles titles during his career, more than any male player at the time of his retirement.",
    "Just Fontaine 1958 FIFA World Cup goals": "Just Fontaine scored 13 goals at the 1958 FIFA World Cup, a record that still stands for goals scored in a single World Cup tournament.",
    "Michael Jordan first NBA championship": "Michael Jordan won his first NBA Championship with the Chicago Bulls in 1991, defeating the Los Angeles Lakers.",
    "Michael Phelps Olympic gold medals": "Michael Phelps is the most successful and most decorated Olympian of all time, with 23 Olympic gold medals, 3 silver, and 2 bronze.",
    "basketball hoop diameter": "A standard basketball hoop has an inside diameter of 18 inches (45.7 cm), as specified by NBA regulations.",
    "most Super Bowl wins NFL team": "The New England Patriots and the Kansas City Chiefs are tied for the most Super Bowl wins with six championships each.",
    "first woman Grand Slam tennis title history": "Molla Bjurstedt Mallory won multiple US National Championships and is considered among the early Grand Slam champions in women's tennis.",
    "marathon distance kilometers": "The marathon is a long-distance foot race with a distance of 42.195 kilometres (26 miles 385 yards).",
    "Inception film director": "Inception is a 2010 science fiction action film written and directed by Christopher Nolan.",
    "The Godfather film release year": "The Godfather is a 1972 American crime film directed by Francis Ford Coppola.",
    "Iron Man Marvel Cinematic Universe actor": "Robert Downey Jr. portrayed Tony Stark / Iron Man in the Marvel Cinematic Universe from 2008 to 2019.",
    "first Academy Award Best Picture winner": "Wings is a 1927 American silent war film that won the first Academy Award for Best Picture at the inaugural ceremony in 1929.",
    "Schindler's List director": "Schindler's List is a 1993 American epic historical drama film directed by Steven Spielberg.",
    "highest grossing film all time": "Avatar (2009) is the highest-grossing film of all time, surpassing Avengers: Endgame after a 2021 re-release brought its total above $2.9 billion.",
    "Joker actor The Dark Knight": "Heath Ledger played the Joker in The Dark Knight (2008), receiving a posthumous Academy Award for Best Supporting Actor.",
    "Titanic 1997 film James Cameron": "Titanic is a 1997 American epic romance and disaster film directed, written, co-produced, and co-edited by James Cameron.",
    "Jurassic Park novel author": "Jurassic Park is a 1990 science fiction novel written by American author Michael Crichton.",
    "Parasite film Bong Joon-ho country": "Parasite is a 2019 South Korean black comedy thriller film directed by Bong Joon-ho. It won the Academy Award for Best Picture, becoming the first South Korean film to do so.",
    "gold chemical symbol element": "Gold is a chemical element with the symbol Au (from Latin: aurum) and atomic number 79.",
    "number of bones adult human body": "The adult human body has 206 bones. At birth, a baby has around 270 to 300 bones; many fuse together during childhood.",
    "speed of light vacuum": "The speed of light in a vacuum is exactly 299,792,458 metres per second (approximately 3×10^8 m/s).",
    "general relativity theory": "General relativity is a theory of gravitation developed by Albert Einstein between 1907 and 1915.",
    "Red Planet solar system": "Mars is the fourth planet from the Sun and is often referred to as the Red Planet due to its reddish appearance.",
    "most abundant gas Earth atmosphere": "The atmosphere of Earth is composed of 78% nitrogen, making it the most abundant gas, followed by 21% oxygen.",
    "human chromosomes number": "Humans normally have 46 chromosomes in each cell, divided into 23 pairs.",
    "carbon atomic number element": "Carbon is a chemical element with symbol C and atomic number 6.",
    "telephone invention Alexander Graham Bell": "Alexander Graham Bell is often credited as the inventor of the first practical telephone, patenting it in 1876.",
    "mitochondria cell function": "The mitochondrion is known as the powerhouse of the cell because it generates most of the cell's supply of ATP used as a source of chemical energy.",
    "World War II end year": "World War II ended in 1945 with the surrender of Germany in May and Japan in September.",
    "first President United States": "George Washington served as the first president of the United States from 1789 to 1797.",
    "French Revolution beginning year": "The French Revolution began in 1789 with the convening of the Estates-General and the storming of the Bastille on 14 July.",
    "first man walk on Moon Apollo": "Neil Armstrong became the first human to walk on the Moon on 20 July 1969, during the Apollo 11 mission.",
    "Julius Caesar Roman Empire": "Julius Caesar was a Roman general and statesman who played a critical role in the events that led to the demise of the Roman Republic and the rise of the Roman Empire.",
    "India independence year": "India gained independence on 15 August 1947 from British rule.",
    "Declaration of Independence author": "Thomas Jefferson was the primary author of the Declaration of Independence, adopted on July 4, 1776.",
    "Berlin Wall fall year": "The Berlin Wall fell on 9 November 1989, leading to the reunification of Germany.",
    "longest reigning British monarch": "Queen Elizabeth II became the longest-reigning British monarch, surpassing Queen Victoria in 2015. She reigned from 1952 until her death in 2022.",
    "Titanic sinking year": "RMS Titanic sank on 15 April 1912 after hitting an iceberg during her maiden voyage from Southampton to New York City.",
    "capital city Australia": "Canberra is the capital city of Australia. It was selected as a compromise between the rival cities of Sydney and Melbourne.",
    "longest river in the world": "The Nile, flowing through northeastern Africa, is often cited as the longest river in the world at approximately 6,650 km. Some measurements place the Amazon river of South America as longer.",
    "smallest country world area": "Vatican City is the smallest country in the world by both area and population, with an area of approximately 0.44 square kilometres.",
    "largest ocean on Earth": "The Pacific Ocean is the largest and deepest of Earth's five oceanic divisions.",
    "capital of Japan": "Tokyo is the capital and most populous city of Japan.",
    "country most natural lakes world": "Canada has the most lakes of any country in the world, containing about 60% of all the world's lakes.",
    "tallest mountain in the world": "Mount Everest, located in the Himalayas on the border of Nepal and Tibet, is the world's tallest mountain at 8,848.86 metres above sea level.",
    "Sahara Desert continent location": "The Sahara Desert is the world's largest hot desert, located in northern Africa across multiple countries.",
    "capital of Brazil": "Brasília is the capital of Brazil. It was purpose-built and inaugurated as the new capital on 21 April 1960, replacing Rio de Janeiro.",
    "most populous country world 2024": "India surpassed China as the world's most populous country in 2023, with a population of over 1.4 billion people.",
}


def fetch_wikipedia_summary(query: str) -> str:
    """Fetch the Wikipedia summary for a search query. Falls back to offline cache."""
    slug = query.strip().replace(" ", "_")
    url = f"{WIKI_API}{requests.utils.quote(slug)}"

    try:
        resp = requests.get(url, headers=HEADERS, timeout=8)
        if resp.status_code == 200:
            data = resp.json()
            text = data.get("extract", "")
            if text:
                return text
        # Try search endpoint fallback
        text = _search_wikipedia(query)
        if text:
            return text
    except Exception:
        pass

    # Use offline cache as final fallback
    return OFFLINE_CACHE.get(query, "")


def _search_wikipedia(query: str) -> str:
    """Use Wikipedia search API to find best matching article."""
    try:
        params = {
            "action": "query",
            "list": "search",
            "srsearch": query,
            "format": "json",
            "srlimit": 1,
        }
        resp = requests.get("https://en.wikipedia.org/w/api.php",
                            params=params, headers=HEADERS, timeout=8)
        if resp.status_code != 200:
            return ""
        results = resp.json().get("query", {}).get("search", [])
        if not results:
            return ""
        title = results[0]["title"]
        slug = title.replace(" ", "_")
        resp2 = requests.get(f"{WIKI_API}{requests.utils.quote(slug)}",
                             headers=HEADERS, timeout=8)
        if resp2.status_code == 200:
            return resp2.json().get("extract", "")
    except Exception:
        pass
    return ""


def verify_answer(ai_answer: str, wiki_text: str, expected_keywords: list) -> dict:
    """
    Compare AI answer against Wikipedia text and expected keywords.
    Returns verdict: Correct | Incorrect | Partial | Unverifiable
    """
    if not wiki_text:
        return {
            "verdict": "Unverifiable",
            "confidence": 0,
            "matched_keyword": None,
            "notes": "No Wikipedia content found for this query.",
        }

    wiki_lower = wiki_text.lower()
    ai_lower   = ai_answer.lower().strip()

    # 1. Keyword appears in both AI answer AND Wikipedia → Correct
    for kw in expected_keywords:
        kw_l = kw.lower()
        if kw_l in wiki_lower and kw_l in ai_lower:
            return {
                "verdict": "Correct",
                "confidence": 95,
                "matched_keyword": kw,
                "notes": f"Keyword '{kw}' verified in both AI answer and Wikipedia.",
            }

    # 2. Keywords found in Wikipedia but NOT in AI answer → Incorrect
    kw_in_wiki = [kw for kw in expected_keywords if kw.lower() in wiki_lower]
    if kw_in_wiki:
        fuzzy_score = rapidfuzz.fuzz.partial_ratio(ai_lower, wiki_lower)
        return {
            "verdict": "Incorrect",
            "confidence": 85,
            "matched_keyword": kw_in_wiki[0],
            "notes": (
                f"Wikipedia confirms '{kw_in_wiki[0]}' but AI answered '{ai_answer}'. "
                f"Fuzzy similarity: {fuzzy_score}%."
            ),
        }

    # 3. Fuzzy match only
    fuzzy_score = rapidfuzz.fuzz.partial_ratio(ai_lower, wiki_lower)
    if fuzzy_score >= 72:
        return {
            "verdict": "Partial",
            "confidence": fuzzy_score,
            "matched_keyword": None,
            "notes": f"High fuzzy similarity ({fuzzy_score}%) but no exact keyword match. Review advised.",
        }

    return {
        "verdict": "Incorrect",
        "confidence": 60,
        "matched_keyword": None,
        "notes": (
            f"No keyword match. AI answered '{ai_answer}'. "
            f"Fuzzy similarity to Wikipedia: {fuzzy_score}%."
        ),
    }


def run_verification(questions: list, delay: float = 0.3) -> list:
    """Run the full verification pipeline."""
    results = []
    total = len(questions)

    for i, q in enumerate(questions, 1):
        print(f"  [{i:02d}/{total}] {q['question'][:65]}...")
        wiki_text = fetch_wikipedia_summary(q["search_query"])
        time.sleep(delay)

        v = verify_answer(q["ai_answer"], wiki_text, q["expected_keywords"])
        results.append({
            "id":              q["id"],
            "category":        q["category"],
            "question":        q["question"],
            "ai_answer":       q["ai_answer"],
            "verdict":         v["verdict"],
            "confidence":      v["confidence"],
            "matched_keyword": v["matched_keyword"] or "—",
            "notes":           v["notes"],
            "wiki_snippet":    wiki_text[:300] + "..." if len(wiki_text) > 300 else wiki_text,
        })

    return results

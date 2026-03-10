"""
Book Cover Collection Script
Fetches book covers from Open Library API, enriched with curated designer
attribution data. Also includes a pre-seeded catalog of notable book covers.
Run once to populate data/covers_catalog.json.
"""

import json
import os
import time
import uuid
import hashlib
import requests
from datetime import datetime, timezone

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
CATALOG_PATH = os.path.join(DATA_DIR, "covers_catalog.json")
DESIGNER_MAP_PATH = os.path.join(DATA_DIR, "designer_map.json")

OPEN_LIBRARY_SEARCH = "https://openlibrary.org/search.json"
OPEN_LIBRARY_COVER = "https://covers.openlibrary.org/b/isbn/{isbn}-L.jpg"

SEED_QUERIES = [
    "Pulitzer Prize fiction",
    "Booker Prize winner",
    "National Book Award",
    "Hugo Award winner",
    "bestseller fiction",
    "modern classic novel",
    "literary fiction award",
    "best fantasy novels",
    "best mystery thriller",
    "best memoir biography",
    "graphic novel award",
    "best science fiction",
    "contemporary fiction",
    "best historical fiction",
    "best young adult fiction",
]

# Pre-seeded notable books with known great covers
# These ensure the catalog always has quality content even if API is unavailable
NOTABLE_BOOKS = [
    {"title": "The Great Gatsby", "authors": ["F. Scott Fitzgerald"], "isbn": "9780743273565", "categories": ["Fiction", "Classics"], "publisher": "Scribner"},
    {"title": "1984", "authors": ["George Orwell"], "isbn": "9780451524935", "categories": ["Fiction", "Dystopian"], "publisher": "Signet Classics"},
    {"title": "To Kill a Mockingbird", "authors": ["Harper Lee"], "isbn": "9780061120084", "categories": ["Fiction", "Classics"], "publisher": "HarperCollins"},
    {"title": "The Catcher in the Rye", "authors": ["J.D. Salinger"], "isbn": "9780316769488", "categories": ["Fiction", "Classics"], "publisher": "Little Brown"},
    {"title": "Beloved", "authors": ["Toni Morrison"], "isbn": "9781400033416", "categories": ["Fiction", "Literary"], "publisher": "Vintage"},
    {"title": "The Road", "authors": ["Cormac McCarthy"], "isbn": "9780307387899", "categories": ["Fiction", "Post-Apocalyptic"], "publisher": "Vintage"},
    {"title": "Kafka on the Shore", "authors": ["Haruki Murakami"], "isbn": "9781400079278", "categories": ["Fiction", "Literary"], "publisher": "Vintage"},
    {"title": "Norwegian Wood", "authors": ["Haruki Murakami"], "isbn": "9780375704024", "categories": ["Fiction", "Literary"], "publisher": "Vintage"},
    {"title": "The Wind-Up Bird Chronicle", "authors": ["Haruki Murakami"], "isbn": "9780679775430", "categories": ["Fiction", "Literary"], "publisher": "Vintage"},
    {"title": "Americanah", "authors": ["Chimamanda Ngozi Adichie"], "isbn": "9780307455925", "categories": ["Fiction", "Literary"], "publisher": "Anchor"},
    {"title": "The Goldfinch", "authors": ["Donna Tartt"], "isbn": "9780316055437", "categories": ["Fiction", "Literary"], "publisher": "Back Bay Books"},
    {"title": "A Little Life", "authors": ["Hanya Yanagihara"], "isbn": "9780385539258", "categories": ["Fiction", "Literary"], "publisher": "Doubleday"},
    {"title": "The Secret History", "authors": ["Donna Tartt"], "isbn": "9781400031702", "categories": ["Fiction", "Thriller"], "publisher": "Vintage"},
    {"title": "Where the Crawdads Sing", "authors": ["Delia Owens"], "isbn": "9780735219090", "categories": ["Fiction", "Mystery"], "publisher": "Putnam"},
    {"title": "Circe", "authors": ["Madeline Miller"], "isbn": "9780316556347", "categories": ["Fiction", "Fantasy"], "publisher": "Back Bay Books"},
    {"title": "The Song of Achilles", "authors": ["Madeline Miller"], "isbn": "9780062060624", "categories": ["Fiction", "Fantasy"], "publisher": "Ecco"},
    {"title": "Normal People", "authors": ["Sally Rooney"], "isbn": "9781984822185", "categories": ["Fiction", "Literary"], "publisher": "Hogarth"},
    {"title": "Beautiful World, Where Are You", "authors": ["Sally Rooney"], "isbn": "9780374602604", "categories": ["Fiction", "Literary"], "publisher": "FSG"},
    {"title": "The Overstory", "authors": ["Richard Powers"], "isbn": "9780393356687", "categories": ["Fiction", "Literary"], "publisher": "Norton"},
    {"title": "Pachinko", "authors": ["Min Jin Lee"], "isbn": "9781455563920", "categories": ["Fiction", "Historical"], "publisher": "Grand Central"},
    {"title": "Educated", "authors": ["Tara Westover"], "isbn": "9780399590504", "categories": ["Memoir", "Nonfiction"], "publisher": "Random House"},
    {"title": "Becoming", "authors": ["Michelle Obama"], "isbn": "9781524763138", "categories": ["Memoir", "Nonfiction"], "publisher": "Crown"},
    {"title": "The Nightingale", "authors": ["Kristin Hannah"], "isbn": "9781250080400", "categories": ["Fiction", "Historical"], "publisher": "St. Martin's Griffin"},
    {"title": "All the Light We Cannot See", "authors": ["Anthony Doerr"], "isbn": "9781501173219", "categories": ["Fiction", "Historical"], "publisher": "Scribner"},
    {"title": "The Underground Railroad", "authors": ["Colson Whitehead"], "isbn": "9780385542364", "categories": ["Fiction", "Historical"], "publisher": "Doubleday"},
    {"title": "Lincoln in the Bardo", "authors": ["George Saunders"], "isbn": "9780812985405", "categories": ["Fiction", "Literary"], "publisher": "Random House"},
    {"title": "The Remains of the Day", "authors": ["Kazuo Ishiguro"], "isbn": "9780679731726", "categories": ["Fiction", "Literary"], "publisher": "Vintage"},
    {"title": "Never Let Me Go", "authors": ["Kazuo Ishiguro"], "isbn": "9781400078776", "categories": ["Fiction", "Dystopian"], "publisher": "Vintage"},
    {"title": "Klara and the Sun", "authors": ["Kazuo Ishiguro"], "isbn": "9780593318171", "categories": ["Fiction", "Literary"], "publisher": "Vintage"},
    {"title": "The Vanishing Half", "authors": ["Brit Bennett"], "isbn": "9780525536291", "categories": ["Fiction", "Literary"], "publisher": "Riverhead"},
    {"title": "My Year of Rest and Relaxation", "authors": ["Ottessa Moshfegh"], "isbn": "9780525522133", "categories": ["Fiction", "Literary"], "publisher": "Penguin"},
    {"title": "Severance", "authors": ["Ling Ma"], "isbn": "9781250214997", "categories": ["Fiction", "Dystopian"], "publisher": "Picador"},
    {"title": "Piranesi", "authors": ["Susanna Clarke"], "isbn": "9781635575798", "categories": ["Fiction", "Fantasy"], "publisher": "Bloomsbury"},
    {"title": "The Hitchhiker's Guide to the Galaxy", "authors": ["Douglas Adams"], "isbn": "9780345391803", "categories": ["Fiction", "Science Fiction"], "publisher": "Del Rey"},
    {"title": "Dune", "authors": ["Frank Herbert"], "isbn": "9780441172719", "categories": ["Fiction", "Science Fiction"], "publisher": "Ace"},
    {"title": "Neuromancer", "authors": ["William Gibson"], "isbn": "9780441569595", "categories": ["Fiction", "Science Fiction"], "publisher": "Ace"},
    {"title": "The Left Hand of Darkness", "authors": ["Ursula K. Le Guin"], "isbn": "9780441478125", "categories": ["Fiction", "Science Fiction"], "publisher": "Ace"},
    {"title": "Slaughterhouse-Five", "authors": ["Kurt Vonnegut"], "isbn": "9780385333481", "categories": ["Fiction", "Classics"], "publisher": "Dial Press"},
    {"title": "Catch-22", "authors": ["Joseph Heller"], "isbn": "9781451626650", "categories": ["Fiction", "Classics"], "publisher": "Simon & Schuster"},
    {"title": "One Hundred Years of Solitude", "authors": ["Gabriel Garcia Marquez"], "isbn": "9780060883287", "categories": ["Fiction", "Literary"], "publisher": "Harper Perennial"},
    {"title": "The House of the Spirits", "authors": ["Isabel Allende"], "isbn": "9781501117015", "categories": ["Fiction", "Literary"], "publisher": "Atria"},
    {"title": "Invisible Man", "authors": ["Ralph Ellison"], "isbn": "9780679732761", "categories": ["Fiction", "Classics"], "publisher": "Vintage"},
    {"title": "The Bell Jar", "authors": ["Sylvia Plath"], "isbn": "9780061148514", "categories": ["Fiction", "Classics"], "publisher": "Harper Perennial"},
    {"title": "On Earth We're Briefly Gorgeous", "authors": ["Ocean Vuong"], "isbn": "9780525562047", "categories": ["Fiction", "Literary"], "publisher": "Penguin"},
    {"title": "The Sympathizer", "authors": ["Viet Thanh Nguyen"], "isbn": "9780802124944", "categories": ["Fiction", "Literary"], "publisher": "Grove Press"},
    {"title": "Homegoing", "authors": ["Yaa Gyasi"], "isbn": "9781101971062", "categories": ["Fiction", "Historical"], "publisher": "Vintage"},
    {"title": "The Brief Wondrous Life of Oscar Wao", "authors": ["Junot Diaz"], "isbn": "9781594483295", "categories": ["Fiction", "Literary"], "publisher": "Riverhead"},
    {"title": "White Teeth", "authors": ["Zadie Smith"], "isbn": "9780375703867", "categories": ["Fiction", "Literary"], "publisher": "Vintage"},
    {"title": "On Beauty", "authors": ["Zadie Smith"], "isbn": "9780143037743", "categories": ["Fiction", "Literary"], "publisher": "Penguin"},
    {"title": "The Corrections", "authors": ["Jonathan Franzen"], "isbn": "9780312421274", "categories": ["Fiction", "Literary"], "publisher": "Picador"},
    {"title": "Freedom", "authors": ["Jonathan Franzen"], "isbn": "9780312576462", "categories": ["Fiction", "Literary"], "publisher": "Picador"},
    {"title": "Atonement", "authors": ["Ian McEwan"], "isbn": "9780385721790", "categories": ["Fiction", "Literary"], "publisher": "Anchor"},
    {"title": "The God of Small Things", "authors": ["Arundhati Roy"], "isbn": "9780812979657", "categories": ["Fiction", "Literary"], "publisher": "Random House"},
    {"title": "The Kite Runner", "authors": ["Khaled Hosseini"], "isbn": "9781594631931", "categories": ["Fiction", "Literary"], "publisher": "Riverhead"},
    {"title": "A Thousand Splendid Suns", "authors": ["Khaled Hosseini"], "isbn": "9781594483851", "categories": ["Fiction", "Literary"], "publisher": "Riverhead"},
    {"title": "The Name of the Wind", "authors": ["Patrick Rothfuss"], "isbn": "9780756404741", "categories": ["Fiction", "Fantasy"], "publisher": "DAW"},
    {"title": "The Night Circus", "authors": ["Erin Morgenstern"], "isbn": "9780385534635", "categories": ["Fiction", "Fantasy"], "publisher": "Anchor"},
    {"title": "Station Eleven", "authors": ["Emily St. John Mandel"], "isbn": "9780385353304", "categories": ["Fiction", "Dystopian"], "publisher": "Vintage"},
    {"title": "The Glass Hotel", "authors": ["Emily St. John Mandel"], "isbn": "9780525521143", "categories": ["Fiction", "Literary"], "publisher": "Vintage"},
    {"title": "Exhalation", "authors": ["Ted Chiang"], "isbn": "9781101947883", "categories": ["Fiction", "Science Fiction"], "publisher": "Vintage"},
    {"title": "The Handmaid's Tale", "authors": ["Margaret Atwood"], "isbn": "9780385490818", "categories": ["Fiction", "Dystopian"], "publisher": "Anchor"},
    {"title": "Oryx and Crake", "authors": ["Margaret Atwood"], "isbn": "9780385721677", "categories": ["Fiction", "Science Fiction"], "publisher": "Anchor"},
    {"title": "The Blind Assassin", "authors": ["Margaret Atwood"], "isbn": "9780385720953", "categories": ["Fiction", "Literary"], "publisher": "Anchor"},
    {"title": "The Power", "authors": ["Naomi Alderman"], "isbn": "9780316547611", "categories": ["Fiction", "Science Fiction"], "publisher": "Back Bay Books"},
    {"title": "An American Marriage", "authors": ["Tayari Jones"], "isbn": "9781616208776", "categories": ["Fiction", "Literary"], "publisher": "Algonquin"},
    {"title": "Such a Fun Age", "authors": ["Kiley Reid"], "isbn": "9780525541905", "categories": ["Fiction", "Literary"], "publisher": "Putnam"},
    {"title": "Hamnet", "authors": ["Maggie O'Farrell"], "isbn": "9780525657606", "categories": ["Fiction", "Historical"], "publisher": "Vintage"},
    {"title": "Shuggie Bain", "authors": ["Douglas Stuart"], "isbn": "9780802148049", "categories": ["Fiction", "Literary"], "publisher": "Grove Press"},
    {"title": "The Nickel Boys", "authors": ["Colson Whitehead"], "isbn": "9780345804983", "categories": ["Fiction", "Historical"], "publisher": "Anchor"},
    {"title": "Interior Chinatown", "authors": ["Charles Yu"], "isbn": "9780307907196", "categories": ["Fiction", "Literary"], "publisher": "Vintage"},
    {"title": "Detransition, Baby", "authors": ["Torrey Peters"], "isbn": "9780593133378", "categories": ["Fiction", "Literary"], "publisher": "One World"},
    {"title": "Matrix", "authors": ["Lauren Groff"], "isbn": "9781594634499", "categories": ["Fiction", "Historical"], "publisher": "Riverhead"},
    {"title": "Cloud Cuckoo Land", "authors": ["Anthony Doerr"], "isbn": "9781982168438", "categories": ["Fiction", "Literary"], "publisher": "Scribner"},
    {"title": "The Seven Husbands of Evelyn Hugo", "authors": ["Taylor Jenkins Reid"], "isbn": "9781501161933", "categories": ["Fiction", "Historical"], "publisher": "Washington Square Press"},
    {"title": "Daisy Jones & The Six", "authors": ["Taylor Jenkins Reid"], "isbn": "9781524798642", "categories": ["Fiction", "Literary"], "publisher": "Ballantine"},
    {"title": "Malibu Rising", "authors": ["Taylor Jenkins Reid"], "isbn": "9781524798659", "categories": ["Fiction", "Literary"], "publisher": "Ballantine"},
    {"title": "Mexican Gothic", "authors": ["Silvia Moreno-Garcia"], "isbn": "9780525620785", "categories": ["Fiction", "Horror"], "publisher": "Del Rey"},
    {"title": "The Invisible Life of Addie LaRue", "authors": ["V.E. Schwab"], "isbn": "9780765387561", "categories": ["Fiction", "Fantasy"], "publisher": "Tor"},
    {"title": "Project Hail Mary", "authors": ["Andy Weir"], "isbn": "9780593135204", "categories": ["Fiction", "Science Fiction"], "publisher": "Ballantine"},
    {"title": "Klara and the Sun", "authors": ["Kazuo Ishiguro"], "isbn": "9780571364886", "categories": ["Fiction", "Literary"], "publisher": "Faber"},
    {"title": "The Midnight Library", "authors": ["Matt Haig"], "isbn": "9780525559474", "categories": ["Fiction", "Literary"], "publisher": "Viking"},
    {"title": "Crying in H Mart", "authors": ["Michelle Zauner"], "isbn": "9781984898951", "categories": ["Memoir", "Nonfiction"], "publisher": "Vintage"},
    {"title": "The Anthropocene Reviewed", "authors": ["John Green"], "isbn": "9780525555216", "categories": ["Nonfiction", "Essays"], "publisher": "Dutton"},
    {"title": "Think Again", "authors": ["Adam Grant"], "isbn": "9781984878106", "categories": ["Nonfiction", "Psychology"], "publisher": "Viking"},
    {"title": "Sapiens", "authors": ["Yuval Noah Harari"], "isbn": "9780062316097", "categories": ["Nonfiction", "History"], "publisher": "Harper Perennial"},
    {"title": "Homo Deus", "authors": ["Yuval Noah Harari"], "isbn": "9780062464347", "categories": ["Nonfiction", "History"], "publisher": "Harper Perennial"},
    {"title": "The Design of Everyday Things", "authors": ["Don Norman"], "isbn": "9780465050659", "categories": ["Nonfiction", "Design"], "publisher": "Basic Books"},
    {"title": "Thinking, Fast and Slow", "authors": ["Daniel Kahneman"], "isbn": "9780374533557", "categories": ["Nonfiction", "Psychology"], "publisher": "FSG"},
    {"title": "Between the World and Me", "authors": ["Ta-Nehisi Coates"], "isbn": "9780812993547", "categories": ["Nonfiction", "Memoir"], "publisher": "One World"},
    {"title": "The Warmth of Other Suns", "authors": ["Isabel Wilkerson"], "isbn": "9780679763888", "categories": ["Nonfiction", "History"], "publisher": "Vintage"},
    {"title": "Just Mercy", "authors": ["Bryan Stevenson"], "isbn": "9780812984965", "categories": ["Nonfiction", "Law"], "publisher": "One World"},
    {"title": "Atomic Habits", "authors": ["James Clear"], "isbn": "9780735211292", "categories": ["Nonfiction", "Self-Help"], "publisher": "Avery"},
    {"title": "The Body Keeps the Score", "authors": ["Bessel van der Kolk"], "isbn": "9780143127741", "categories": ["Nonfiction", "Psychology"], "publisher": "Penguin"},
    {"title": "Born a Crime", "authors": ["Trevor Noah"], "isbn": "9780399588198", "categories": ["Memoir", "Nonfiction"], "publisher": "One World"},
    {"title": "When Breath Becomes Air", "authors": ["Paul Kalanithi"], "isbn": "9780812988406", "categories": ["Memoir", "Nonfiction"], "publisher": "Random House"},
    {"title": "Know My Name", "authors": ["Chanel Miller"], "isbn": "9780735223714", "categories": ["Memoir", "Nonfiction"], "publisher": "Penguin"},
    {"title": "Minor Feelings", "authors": ["Cathy Park Hong"], "isbn": "9781984820365", "categories": ["Nonfiction", "Essays"], "publisher": "One World"},
    {"title": "In the Dream House", "authors": ["Carmen Maria Machado"], "isbn": "9781644450383", "categories": ["Memoir", "Nonfiction"], "publisher": "Graywolf"},
    {"title": "The Argonauts", "authors": ["Maggie Nelson"], "isbn": "9781555977351", "categories": ["Memoir", "Nonfiction"], "publisher": "Graywolf"},
    {"title": "Crying in H Mart", "authors": ["Michelle Zauner"], "isbn": "9780525657743", "categories": ["Memoir", "Nonfiction"], "publisher": "Knopf"},
    {"title": "Luster", "authors": ["Raven Leilani"], "isbn": "9780374194321", "categories": ["Fiction", "Literary"], "publisher": "FSG"},
    {"title": "Assembly", "authors": ["Natasha Brown"], "isbn": "9780316268608", "categories": ["Fiction", "Literary"], "publisher": "Little Brown"},
    {"title": "Burnt Sugar", "authors": ["Avni Doshi"], "isbn": "9781468316506", "categories": ["Fiction", "Literary"], "publisher": "Overlook"},
    {"title": "Bewilderment", "authors": ["Richard Powers"], "isbn": "9780393881141", "categories": ["Fiction", "Literary"], "publisher": "Norton"},
    {"title": "The Promise", "authors": ["Damon Galgut"], "isbn": "9781609457006", "categories": ["Fiction", "Literary"], "publisher": "Europa"},
]


def load_designer_map():
    if os.path.exists(DESIGNER_MAP_PATH):
        with open(DESIGNER_MAP_PATH, "r") as f:
            return json.load(f)
    return {}


def dedup_key(title, authors):
    raw = f"{title.lower().strip()}|{'|'.join(a.lower().strip() for a in sorted(authors))}"
    return hashlib.md5(raw.encode()).hexdigest()


def fetch_open_library(query, limit=20):
    """Fetch books from Open Library Search API."""
    params = {"q": query, "limit": limit, "fields": "title,author_name,isbn,subject,publisher,cover_i"}
    try:
        resp = requests.get(OPEN_LIBRARY_SEARCH, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        return data.get("docs", [])
    except requests.RequestException as e:
        print(f"  Error fetching '{query}': {e}")
        return []


def extract_from_open_library(doc):
    """Extract cover info from an Open Library search result."""
    title = doc.get("title", "")
    authors = doc.get("author_name", [])
    if not title or not authors:
        return None

    # Get ISBN (prefer ISBN-13)
    isbns = doc.get("isbn", [])
    isbn = ""
    for i in isbns:
        if len(i) == 13:
            isbn = i
            break
    if not isbn and isbns:
        isbn = isbns[0]

    # Cover URL from cover_i (Open Library cover ID)
    cover_url = ""
    cover_id = doc.get("cover_i")
    if cover_id:
        cover_url = f"https://covers.openlibrary.org/b/id/{cover_id}-L.jpg"
    elif isbn:
        cover_url = OPEN_LIBRARY_COVER.format(isbn=isbn)

    if not cover_url:
        return None

    # Categories from subjects (take first 3)
    subjects = doc.get("subject", [])[:3]

    # Publisher (take first)
    publishers = doc.get("publisher", [])
    publisher = publishers[0] if publishers else ""

    return {
        "title": title,
        "authors": authors[:3],  # Limit to 3 authors
        "isbn": isbn,
        "cover_url": cover_url,
        "categories": subjects,
        "publisher": publisher,
        "source": "open_library",
    }


def collect():
    designer_map = load_designer_map()
    seen_keys = set()
    catalog = []

    print(f"Designer map has {len(designer_map)} entries.\n")

    # Phase 1: Add pre-seeded notable books
    print("Phase 1: Adding pre-seeded notable books...")
    for book in NOTABLE_BOOKS:
        key = dedup_key(book["title"], book["authors"])
        if key in seen_keys:
            continue
        seen_keys.add(key)

        isbn = book["isbn"]
        cover_url = OPEN_LIBRARY_COVER.format(isbn=isbn)

        # Normalize ISBN for designer lookup (add hyphens format)
        designer_info = designer_map.get(isbn, {})
        # Also try with hyphens
        for dm_isbn in designer_map:
            if dm_isbn.replace("-", "") == isbn:
                designer_info = designer_map[dm_isbn]
                break

        entry = {
            "id": str(uuid.uuid4()),
            "title": book["title"],
            "authors": book["authors"],
            "isbn": isbn,
            "cover_url": cover_url,
            "categories": book.get("categories", []),
            "publisher": book.get("publisher", ""),
            "designer": designer_info.get("designer", ""),
            "design_firm": designer_info.get("design_firm", ""),
            "source": "curated",
            "collected_at": datetime.now(timezone.utc).isoformat(),
        }
        catalog.append(entry)

    print(f"  Added {len(catalog)} pre-seeded books.\n")

    # Phase 2: Search Open Library for more books
    print(f"Phase 2: Searching Open Library ({len(SEED_QUERIES)} queries)...")
    for i, query in enumerate(SEED_QUERIES):
        print(f"[{i+1}/{len(SEED_QUERIES)}] Querying: {query}")
        docs = fetch_open_library(query, limit=20)
        print(f"  Got {len(docs)} results")
        added = 0

        for doc in docs:
            info = extract_from_open_library(doc)
            if not info:
                continue

            key = dedup_key(info["title"], info["authors"])
            if key in seen_keys:
                continue
            seen_keys.add(key)

            # Enrich with designer info
            isbn = info["isbn"]
            designer_info = designer_map.get(isbn, {})
            for dm_isbn in designer_map:
                if dm_isbn.replace("-", "") == isbn:
                    designer_info = designer_map[dm_isbn]
                    break

            info["designer"] = designer_info.get("designer", "")
            info["design_firm"] = designer_info.get("design_firm", "")
            info["id"] = str(uuid.uuid4())
            info["collected_at"] = datetime.now(timezone.utc).isoformat()
            catalog.append(info)
            added += 1

        print(f"  Added {added} new books")
        # Respect rate limits
        time.sleep(2)

    # Save catalog
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(CATALOG_PATH, "w") as f:
        json.dump(catalog, f, indent=2)

    # Stats
    with_designer = sum(1 for c in catalog if c["designer"])
    print(f"\nCollection complete!")
    print(f"  Total covers: {len(catalog)}")
    print(f"  With designer info: {with_designer}")
    print(f"  Saved to: {CATALOG_PATH}")


if __name__ == "__main__":
    collect()

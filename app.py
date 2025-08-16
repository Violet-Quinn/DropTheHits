import os
import requests
from bs4 import BeautifulSoup
from flask import Flask, render_template, request, session, abort, flash
from spotipy import Spotify
from spotipy.oauth2 import SpotifyOAuth
from dotenv import load_dotenv

# ---------- Config ----------
load_dotenv()

SPOTIFY_CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
SPOTIFY_CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")
SPOTIFY_REDIRECT_URI = os.getenv("SPOTIFY_REDIRECT_URI")  # Must match Spotify Dev Dashboard
FLASK_SECRET_KEY = os.getenv("FLASK_SECRET_KEY")
SCOPE = "playlist-modify-public"

app = Flask(__name__, static_url_path="/static")
app.secret_key = FLASK_SECRET_KEY or "dev-secret"


# ---------- Helpers ----------
def fetch_billboard(date="latest", top_n=10):
    """Scrape Billboard Hot 100 for the given date."""
    base_url = "https://www.billboard.com/charts/hot-100/"
    url = base_url if date.lower() == "latest" else f"{base_url}{date}/"

    try:
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
        r.raise_for_status()
    except requests.RequestException as e:
        flash(f"Billboard fetch failed: {e}", "error")
        return [], date

    soup = BeautifulSoup(r.text, "html.parser")
    songs = []

    for row in soup.select("ul.o-chart-results-list-row"):
        container = row.select_one("li.a-chart-result-item-container")
        if not container:
            continue

        title = container.select_one("h3#title-of-a-story")
        artist = container.select_one("span.c-label.a-no-trucate")
        cover = row.select_one("img.c-lazy-image__img")

        if not title or not artist:
            continue

        songs.append({
            "title": title.get_text(strip=True),
            "artist": artist.get_text(" ", strip=True),  # No stripping beyond HTML cleanup
            "image": cover.get("data-lazy-src") or cover.get("src") if cover else "https://via.placeholder.com/180"
        })

        if len(songs) >= top_n:
            break

    chart_date = soup.select_one("span.c-label.a-font-primary-s")
    return songs, (chart_date.get_text(strip=True) if chart_date else date)


def get_spotify():
    """Get an authenticated Spotify client or refresh the token."""
    token_info = session.get("token_info")
    if not token_info:
        return None

    sp_oauth = SpotifyOAuth(
        client_id=SPOTIFY_CLIENT_ID,
        client_secret=SPOTIFY_CLIENT_SECRET,
        redirect_uri=SPOTIFY_REDIRECT_URI,
        scope=SCOPE
    )

    if sp_oauth.is_token_expired(token_info):
        token_info = sp_oauth.refresh_access_token(token_info["refresh_token"])
        session["token_info"] = token_info

    return Spotify(auth=token_info["access_token"])


def spotify_login_console():
    """Perform console-based Spotify auth."""
    sp_oauth = SpotifyOAuth(
        client_id=SPOTIFY_CLIENT_ID,
        client_secret=SPOTIFY_CLIENT_SECRET,
        redirect_uri=SPOTIFY_REDIRECT_URI,
        scope=SCOPE
    )
    auth_url = sp_oauth.get_authorize_url()
    print("\n--- Spotify Authorization Required ---")
    print(f"1. Open this URL in a browser:\n{auth_url}")
    redirected_url = input("2. Paste the full redirect URL here: ").strip()
    code = sp_oauth.parse_response_code(redirected_url)
    token_info = sp_oauth.get_access_token(code)
    session["token_info"] = token_info
    return Spotify(auth=token_info["access_token"])


# ---------- Routes ----------
@app.route("/", methods=["GET", "POST"])
def index():
    date = "latest"
    top_n = 10

    if request.method == "POST":
        date = request.form.get("date", "").strip() or date
        top_n = int(request.form.get("top_n", top_n))
    else:
        date = request.args.get("date", "").strip() or date
        top_n = int(request.args.get("top_n", top_n))

    songs, resolved_date = fetch_billboard(date, top_n=top_n)
    return render_template("index.html", songs=songs, date=resolved_date, top_n=top_n)


@app.route("/create_playlist")
def create_playlist():
    sp = get_spotify() or spotify_login_console()

    date = request.args.get("date", "latest").strip() or "latest"
    top_n = int(request.args.get("top_n", 10))
    songs, resolved_date = fetch_billboard(date, top_n=top_n)

    if not songs:
        abort(500, description="No songs found.")

    track_uris = []
    for song in songs:
        try:
            # First try exact search
            query_exact = f'track:"{song["title"]}" artist:"{song["artist"]}"'
            result = sp.search(q=query_exact, type="track", limit=1)
            items = result.get("tracks", {}).get("items", [])

            # If exact search fails, try loose search
            if not items:
                query_loose = f'{song["title"]} {song["artist"]}'
                result = sp.search(q=query_loose, type="track", limit=1)
                items = result.get("tracks", {}).get("items", [])

            if items:
                track_uris.append(items[0]["uri"])
            else:
                print(f"❌ Not found on Spotify: {song['title']} - {song['artist']}")
        except Exception as e:
            print(f"⚠️ Error searching for {song['title']} - {song['artist']}: {e}")
            continue

    if not track_uris:
        abort(500, description="No tracks matched on Spotify.")

    playlist = sp.user_playlist_create(
        user=sp.current_user()["id"],
        name=f"Billboard Top {len(track_uris)} {resolved_date}"
    )
    sp.playlist_add_items(playlist["id"], track_uris)

    playlist_url = playlist["external_urls"]["spotify"]

    return f"""
    <script>
        window.open("{playlist_url}", "_blank");
        window.history.back();
    </script>
    """


# ---------- Run ----------
if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=8888)

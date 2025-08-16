#  DropTheHits

A Flask web application that scrapes the **Billboard Hot 100** chart for any date and automatically creates a **Spotify playlist** with the top songs.  

This project combines **web scraping** (Billboard) and **Spotify’s Web API** to bring charts to your music library.  

---

##  Features  

-  Fetch Billboard Hot 100 songs for **any given date** (default: latest chart).  
-  Scrape song **title, artist, and cover image** from Billboard.  
-  Search and match tracks on **Spotify** (exact + fallback loose search).  
-  Create a **Spotify playlist** automatically with one click.  
-  Console-based or web-based **Spotify OAuth** authentication.  
-  Configurable number of top songs (`top_n`).  

---

## 🛠️ Tech Stack  

- **Flask** – Web framework  
- **Spotipy** – Python client for Spotify Web API  
- **BeautifulSoup4** – Web scraping Billboard charts  
- **Requests** – HTTP requests  
- **Dotenv** – Environment variable management  

---

## 📂 Project Structure  

.
├── app.py # Main Flask application
├── templates/
│ └── index.html # Homepage template
├── static/ # CSS, JS, images
├── .env # Environment variables
├── requirements.txt # Python dependencies
└── README.md # Project documentation


---

## ⚙️ Setup & Installation  

### 1. Clone the repository  
```bash
git clone https://github.com/your-username/billboard-to-spotify.git
cd billboard-to-spotify
```

### 2. Create a virtual environment & install dependencies
```bash
python -m venv venv
source venv/bin/activate   # Linux/macOS
venv\Scripts\activate      # Windows

pip install -r requirements.txt
```

### 3. Set up Spotify Developer App
Go to the Spotify Developer Dashboard.
Create an app and note down:
Client ID
Client Secret
Redirect URI (e.g. http://127.0.0.1:8888/callback)
Add these values to your .env file:
```bash
SPOTIFY_CLIENT_ID=your-client-id
SPOTIFY_CLIENT_SECRET=your-client-secret
SPOTIFY_REDIRECT_URI=http://127.0.0.1:8888/callback
FLASK_SECRET_KEY=your-random-secret
```

### 4. Run the application
```bash
python app.py
```

Open in browser:
http://127.0.0.1:8888


## Usage

Enter a Billboard chart date (YYYY-MM-DD) or leave it as latest.
Choose how many top songs you want (top_n).
Click "Create Spotify Playlist".
Authenticate with Spotify (first time only).


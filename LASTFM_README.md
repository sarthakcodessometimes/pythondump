# Last.fm Music Recommendation App 🎵

**Beginner-friendly project using Python, Pandas, SQL, and Last.fm API**

## Why Last.fm?
✅ Easier than Spotify - no OAuth complexity
✅ Free API key in 1 minute
✅ 60,000 requests per day (more than enough!)
✅ Simple HTTP requests using `requests` library

---

## Quick Setup (5 Minutes!)

### Step 1: Install Libraries
```bash
pip install -r lastfm_requirements.txt
```

### Step 2: Get Last.fm API Key
1. Go to https://www.last.fm/api/account/create
2. Fill in the form:
   - **Application name:** Music Recommendation App
   - **Description:** Learning project for music recommendations
3. Click "Submit"
4. Copy your **API Key** and **Shared Secret**

### Step 3: Setup Database
```bash
mysql -u root -p < lastfm_setup.sql
```

Or in MySQL Workbench, run the `lastfm_setup.sql` file.

### Step 4: Add Your Credentials
Open `lastfm_main.py` and edit:
```python
LASTFM_API_KEY = 'paste_your_api_key_here'
LASTFM_API_SECRET = 'paste_your_shared_secret_here'
DB_PASSWORD = 'your_mysql_password'
```

### Step 5: Run!
```bash
python lastfm_main.py
```

---

## What the Code Does

### 1. Search for Tracks
```python
results = search_tracks("love", limit=5)
```
- Searches Last.fm for tracks matching "love"
- Returns pandas DataFrame with track info

**Example Output:**
```
        name           artist        listeners
0   Love Story      Taylor Swift    1234567
1   Lovely         Billie Eilish    987654
```

---

### 2. Get Track Details
```python
info = get_track_info("Coldplay", "Yellow")
```
- Gets detailed info: listeners, playcount, tags/genres
- Tags tell you the genre (rock, pop, indie, etc.)

**Example Output:**
```
Track: Yellow
Artist: Coldplay
Listeners: 2,456,789
Tags: rock, britpop, alternative
```

---

### 3. Find Similar Tracks
```python
similar = get_similar_tracks("Coldplay", "Yellow", limit=10)
```
- Finds tracks similar to the one you specify
- Returns match score (how similar, 0-1)

**Example Output:**
```
        name                artist           match_score
0   Fix You             Coldplay             0.95
1   The Scientist       Coldplay             0.92
2   Clocks              Coldplay             0.88
```

---

### 4. Get Tracks by Genre
```python
rock_tracks = get_tracks_by_genre("rock", limit=10)
```
- Gets top tracks in a specific genre
- Try: "rock", "pop", "jazz", "hip-hop", "indie", "electronic"

---

### 5. Like Tracks (Save User Preferences)
```python
like_track(db, user_id=1, artist="Coldplay", track_name="Yellow")
```
- Saves a track to user's favorites
- Stored in database for recommendations

---

### 6. Get Recommendations
```python
recommendations = get_recommendations_for_user(db, user_id=1, limit=10)
```
- Analyzes user's liked tracks
- Finds their favorite genre
- Recommends similar tracks

**How it works:**
1. Gets your liked tracks
2. Finds most common genre/tag
3. Gets top tracks in that genre
4. Returns as recommendations!

---

## Database Tables

### Table: tracks
Stores track information
```sql
SELECT * FROM tracks;
```

| id | name | artist | listeners | tags | url |
|----|------|--------|-----------|------|-----|
| 1 | Yellow | Coldplay | 2456789 | rock, britpop | https://... |

### Table: user_likes
Tracks which songs users like
```sql
SELECT * FROM user_likes WHERE user_id = 1;
```

| id | user_id | track_id | liked_at |
|----|---------|----------|----------|
| 1 | 1 | 1 | 2024-01-15 10:30:00 |

### Table: recommendations
Stores generated recommendations
```sql
SELECT * FROM recommendations WHERE user_id = 1;
```

| id | user_id | track_id | score | created_at |
|----|---------|----------|-------|------------|
| 1 | 1 | 5 | 850000 | 2024-01-15 11:00:00 |

---

## Last.fm API Methods Used

### 1. track.search
Search for tracks
```
http://ws.audioscrobbler.com/2.0/?method=track.search&track=yellow
```

### 2. track.getInfo
Get track details and tags
```
http://ws.audioscrobbler.com/2.0/?method=track.getInfo&artist=coldplay&track=yellow
```

### 3. track.getSimilar
Find similar tracks
```
http://ws.audioscrobbler.com/2.0/?method=track.getsimilar&artist=coldplay&track=yellow
```

### 4. tag.getTopTracks
Get top tracks by genre
```
http://ws.audioscrobbler.com/2.0/?method=tag.gettoptracks&tag=rock
```

All requests need: `&api_key=YOUR_KEY&format=json`

---

## Practice Exercises

### Exercise 1: Search Your Favorite Song
```python
results = search_tracks("your_favorite_song", limit=10)
print(results)
```

### Exercise 2: Build Your Music Profile
```python
# Like 10 songs you enjoy
like_track(db, 1, "Artist Name", "Song Name")
# ... repeat 10 times

# Then get recommendations
recommendations = get_recommendations_for_user(db, 1, limit=20)
print(recommendations)
```

### Exercise 3: Explore Genres
```python
genres = ["rock", "pop", "jazz", "electronic", "hip-hop"]

for genre in genres:
    print(f"\n--- Top {genre} tracks ---")
    tracks = get_tracks_by_genre(genre, limit=5)
    print(tracks)
```

### Exercise 4: Analyze Your Taste
```sql
-- Run in MySQL to see your favorite genres
SELECT 
    SUBSTRING_INDEX(tags, ',', 1) as genre,
    COUNT(*) as count
FROM user_likes ul
JOIN tracks t ON ul.track_id = t.id
WHERE ul.user_id = 1
GROUP BY genre
ORDER BY count DESC;
```

---

## Common Errors

### "Invalid API Key"
✅ Check you pasted the correct API key
✅ Make sure there's no extra spaces

### "Database connection error"
✅ MySQL is running
✅ Password is correct
✅ Database `music_app` exists

### "Empty DataFrame"
✅ Check your search term
✅ Some tracks might not exist on Last.fm

---

## What You'll Learn

**Python Skills:**
- Making HTTP requests with `requests` library
- Working with JSON data
- Using pandas DataFrames
- Functions and error handling

**SQL Skills:**
- Creating tables with foreign keys
- INSERT with ON DUPLICATE KEY UPDATE
- JOIN queries across tables
- Aggregate functions (COUNT, etc.)

**API Skills:**
- Making API requests
- Parsing JSON responses
- Working with rate limits
- Building queries with parameters

---

## Next Steps

1. **Make it interactive** - Add `input()` to let users search
2. **Track listening history** - Add timestamp for each play
3. **Multiple users** - Let friends use it and compare tastes
4. **Visualize data** - Use matplotlib to chart your music taste
5. **Web interface** - Build a Flask app (later!)

---

**Happy coding! 🎵**

Remember: The best way to learn is by experimenting. Change the code, break it, fix it, and learn!

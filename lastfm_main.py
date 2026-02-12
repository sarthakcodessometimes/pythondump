"""
Simple Music Recommendation App - Last.fm Version
Perfect for beginners! Just uses Python basics, pandas, and SQL
"""

import pandas as pd
import mysql.connector
import requests  # For Last.fm API calls
import json

# ==================== YOUR CREDENTIALS ====================
# Get these from https://www.last.fm/api/account/create

LASTFM_API_KEY = '39e2fe6480f0cb34e6607ea818060eff'
LASTFM_API_SECRET = '6cb4b647f023106a953f4ce962c846d9'

DB_HOST = '127.0.0.1'
DB_USER = 'root'
DB_PASSWORD = 'database69'
DB_NAME = 'music_app'


# ==================== STEP 1: CONNECT TO LAST.FM ====================

def test_lastfm_connection():
    """Test if your API key works"""
    url = 'http://ws.audioscrobbler.com/2.0/'
    params = {
        'method': 'chart.gettopartists',
        'api_key': LASTFM_API_KEY,
        'format': 'json',
        'limit': 5
    }

    response = requests.get(url, params=params)

    if response.status_code == 200:
        print("✓ Connected to Last.fm API!")
        data = response.json()
        print(f"✓ API is working! Found {len(data['artists']['artist'])} top artists")
        return True
    else:
        print(f"✗ Connection failed: {response.status_code}")
        print("Check your API key!")
        return False


# ==================== STEP 2: CONNECT TO DATABASE ====================

def connect_database():
    """Connect to MySQL database"""
    try:
        connection = mysql.connector.connect(
            host="local_host",
            user="root",
            password="database69",
            database="music_app"
        )
        print("✓ Connected to database!")
        return connection
    except mysql.connector.Error as e:
        print(f"✗ Database connection failed: {e}")
        return None


# ==================== STEP 3: SEARCH FOR TRACKS ====================

def search_tracks(track_name, limit=5):
    """Search for tracks on Last.fm"""
    url = 'http://ws.audioscrobbler.com/2.0/'
    params = {
        'method': 'track.search',
        'track': track_name,
        'api_key': LASTFM_API_KEY,
        'format': 'json',
        'limit': limit
    }

    response = requests.get(url, params=params)

    if response.status_code == 200:
        data = response.json()

        # Extract track info
        tracks = []
        if 'results' in data and 'trackmatches' in data['results']:
            for track in data['results']['trackmatches']['track']:
                tracks.append({
                    'name': track['name'],
                    'artist': track['artist'],
                    'listeners': int(track.get('listeners', 0)),
                    'url': track['url']
                })

        # Convert to DataFrame
        df = pd.DataFrame(tracks)
        return df
    else:
        print(f"Search failed: {response.status_code}")
        return pd.DataFrame()


# ==================== STEP 4: GET TRACK INFO ====================

def get_track_info(artist, track):
    """Get detailed info about a track"""
    url = 'http://ws.audioscrobbler.com/2.0/'
    params = {
        'method': 'track.getInfo',
        'artist': artist,
        'track': track,
        'api_key': LASTFM_API_KEY,
        'format': 'json'
    }

    response = requests.get(url, params=params)

    if response.status_code == 200:
        data = response.json()

        if 'track' in data:
            track_data = data['track']

            # Extract tags (genres)
            tags = []
            if 'toptags' in track_data and 'tag' in track_data['toptags']:
                tags = [tag['name'] for tag in track_data['toptags']['tag'][:3]]

            info = {
                'name': track_data.get('name', track),
                'artist': track_data['artist']['name'],
                'listeners': int(track_data.get('listeners', 0)),
                'playcount': int(track_data.get('playcount', 0)),
                'tags': ', '.join(tags),
                'url': track_data.get('url', '')
            }

            return info

    return None


# ==================== STEP 5: GET SIMILAR TRACKS ====================

def get_similar_tracks(artist, track, limit=10):
    """Find tracks similar to a given track"""
    url = 'http://ws.audioscrobbler.com/2.0/'
    params = {
        'method': 'track.getsimilar',
        'artist': artist,
        'track': track,
        'api_key': LASTFM_API_KEY,
        'format': 'json',
        'limit': limit
    }

    response = requests.get(url, params=params)

    if response.status_code == 200:
        data = response.json()

        similar = []
        if 'similartracks' in data and 'track' in data['similartracks']:
            for track in data['similartracks']['track']:
                similar.append({
                    'name': track['name'],
                    'artist': track['artist']['name'],
                    'match_score': float(track.get('match', 0)),
                    'url': track.get('url', '')
                })

        df = pd.DataFrame(similar)
        return df

    return pd.DataFrame()


# ==================== STEP 6: GET TOP TRACKS BY TAG/GENRE ====================

def get_tracks_by_genre(genre, limit=10):
    """Get top tracks for a specific genre/tag"""
    url = 'http://ws.audioscrobbler.com/2.0/'
    params = {
        'method': 'tag.gettoptracks',
        'tag': genre,
        'api_key': LASTFM_API_KEY,
        'format': 'json',
        'limit': limit
    }

    response = requests.get(url, params=params)

    if response.status_code == 200:
        data = response.json()

        tracks = []
        if 'tracks' in data and 'track' in data['tracks']:
            for track in data['tracks']['track']:
                tracks.append({
                    'name': track['name'],
                    'artist': track['artist']['name'],
                    'listeners': int(track.get('listeners', 0)),
                    'url': track.get('url', '')
                })

        df = pd.DataFrame(tracks)
        return df

    return pd.DataFrame()


# ==================== STEP 7: SAVE TRACK TO DATABASE ====================

def save_track_to_db(connection, track_data):
    """Save a track to the database"""
    cursor = connection.cursor()

    query = """
    INSERT INTO tracks (name, artist, listeners, playcount, tags, url)
    VALUES (%s, %s, %s, %s, %s, %s)
    ON DUPLICATE KEY UPDATE 
        listeners = %s,
        playcount = %s
    """

    values = (
        track_data['name'],
        track_data['artist'],
        track_data.get('listeners', 0),
        track_data.get('playcount', 0),
        track_data.get('tags', ''),
        track_data.get('url', ''),
        track_data.get('listeners', 0),
        track_data.get('playcount', 0)
    )

    cursor.execute(query, values)
    connection.commit()
    cursor.close()
    print(f"✓ Saved: {track_data['name']} by {track_data['artist']}")


# ==================== STEP 8: SAVE USER'S LIKED TRACK ====================

def like_track(connection, user_id, artist, track_name):
    """Mark a track as liked by user"""
    cursor = connection.cursor()

    # First, get or create the track
    query_check = "SELECT id FROM tracks WHERE name = %s AND artist = %s"
    cursor.execute(query_check, (track_name, artist))
    result = cursor.fetchone()

    if result:
        track_id = result[0]
    else:
        # Track doesn't exist, insert it
        query_insert = """
        INSERT INTO tracks (name, artist, listeners, playcount)
        VALUES (%s, %s, 0, 0)
        """
        cursor.execute(query_insert, (track_name, artist))
        connection.commit()
        track_id = cursor.lastrowid

    # Now add to user_likes
    query_like = """
    INSERT INTO user_likes (user_id, track_id)
    VALUES (%s, %s)
    """

    try:
        cursor.execute(query_like, (user_id, track_id))
        connection.commit()
        print(f"✓ Liked: {track_name} by {artist}")
    except mysql.connector.Error as e:
        if "Duplicate entry" in str(e):
            print(f"Already liked this track!")
        else:
            print(f"Error: {e}")

    cursor.close()


# ==================== STEP 9: GET USER'S FAVORITE TRACKS ====================

def get_user_favorites(connection, user_id):
    """Get tracks that user liked"""
    query = """
    SELECT t.name, t.artist, t.tags, t.listeners
    FROM user_likes ul
    JOIN tracks t ON ul.track_id = t.id
    WHERE ul.user_id = %s
    ORDER BY ul.liked_at DESC
    """

    df = pd.read_sql(query, connection, params=(user_id,))
    return df


# ==================== STEP 10: GET RECOMMENDATIONS ====================

def get_recommendations_for_user(connection, user_id, limit=10):
    """Get personalized recommendations based on user's likes"""

    # Get user's favorite tracks
    favorites = get_user_favorites(connection, user_id)

    if len(favorites) == 0:
        print("User hasn't liked any tracks yet!")
        return pd.DataFrame()

    # Get tags from user's favorites
    all_tags = []
    for tags in favorites['tags']:
        if tags:
            all_tags.extend([tag.strip() for tag in tags.split(',')])

    # Find most common tag
    if all_tags:
        tag_counts = pd.Series(all_tags).value_counts()
        favorite_genre = tag_counts.index[0]
        print(f"User's favorite genre: {favorite_genre}")

        # Get recommendations based on favorite genre
        recommendations = get_tracks_by_genre(favorite_genre, limit=limit)
        return recommendations
    else:
        # Use first favorite track to find similar
        first_track = favorites.iloc[0]
        print(f"Finding tracks similar to: {first_track['name']}")
        recommendations = get_similar_tracks(
            first_track['artist'],
            first_track['name'],
            limit=limit
        )
        return recommendations


# ==================== STEP 11: SAVE RECOMMENDATIONS ====================

def save_recommendations(connection, user_id, recommendations_df):
    """Save recommendations to database"""
    cursor = connection.cursor()

    for _, row in recommendations_df.iterrows():
        # First check if track exists
        query_check = "SELECT id FROM tracks WHERE name = %s AND artist = %s"
        cursor.execute(query_check, (row['name'], row['artist']))
        result = cursor.fetchone()

        if result:
            track_id = result[0]
        else:
            # Insert track
            query_insert = """
            INSERT INTO tracks (name, artist, listeners)
            VALUES (%s, %s, %s)
            """
            cursor.execute(query_insert, (row['name'], row['artist'], row.get('listeners', 0)))
            connection.commit()
            track_id = cursor.lastrowid

        # Save recommendation
        score = row.get('match_score', row.get('listeners', 0))
        query_rec = """
        INSERT INTO recommendations (user_id, track_id, score)
        VALUES (%s, %s, %s)
        """
        cursor.execute(query_rec, (user_id, track_id, score))

    connection.commit()
    cursor.close()
    print(f"✓ Saved {len(recommendations_df)} recommendations!")


# ==================== MAIN PROGRAM ====================

def main():
    """Main program - try everything!"""

    print("\n🎵 Last.fm Music Recommendation App 🎵\n")

    # Step 1: Test Last.fm connection
    print("--- Testing Last.fm API ---")
    if not test_lastfm_connection():
        print("Please check your API key and try again!")
        return

    # Step 2: Connect to database
    print("\n--- Connecting to Database ---")
    db = connect_database()
    if not db:
        print("Please check your database settings!")
        return

    # Step 3: Search for tracks
    print("\n--- Searching for tracks ---")
    results = search_tracks("love", limit=5)
    print(results)

    # Step 4: Get info about a specific track
    print("\n--- Getting track details ---")
    if len(results) > 0:
        first_track = results.iloc[0]
        info = get_track_info(first_track['artist'], first_track['name'])
        if info:
            print(f"\nTrack: {info['name']}")
            print(f"Artist: {info['artist']}")
            print(f"Listeners: {info['listeners']:,}")
            print(f"Tags: {info['tags']}")

            # Save to database
            save_track_to_db(db, info)

    # Step 5: Get similar tracks
    print("\n--- Finding similar tracks ---")
    similar = get_similar_tracks("Coldplay", "Yellow", limit=5)
    print(similar)

    # Step 6: Get tracks by genre
    print("\n--- Getting rock tracks ---")
    rock_tracks = get_tracks_by_genre("rock", limit=5)
    print(rock_tracks)

    # Step 7: Like some tracks (simulate user behavior)
    print("\n--- Liking tracks for user 1 ---")
    like_track(db, user_id=1, artist="Coldplay", track_name="Yellow")
    like_track(db, user_id=1, artist="Radiohead", track_name="Creep")

    # Step 8: Get user's favorites
    print("\n--- User's favorite tracks ---")
    favorites = get_user_favorites(db, user_id=1)
    print(favorites)

    # Step 9: Generate recommendations
    print("\n--- Generating recommendations for user 1 ---")
    recommendations = get_recommendations_for_user(db, user_id=1, limit=10)
    if len(recommendations) > 0:
        print(recommendations)

        # Save recommendations
        save_recommendations(db, user_id=1, recommendations_df=recommendations)

    # Close database
    db.close()
    print("\n✓ Done! Check your database for saved data.")


# ==================== RUN THE PROGRAM ====================

if __name__ == "__main__":
    main()

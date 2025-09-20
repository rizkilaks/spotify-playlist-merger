import spotipy
from spotipy.oauth2 import SpotifyOAuth
import os
from dotenv import load_dotenv

load_dotenv()

CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")
REDIRECT_URL = os.getenv("SPOTIFY_REDIRECT_URL")


sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
    client_id = CLIENT_ID,
    client_secret = CLIENT_SECRET,
    redirect_uri = REDIRECT_URL,
    scope="playlist-modify-private playlist-modify-public playlist-read-private"
))

def get_tracks(playlist_id):
    results = sp.playlist_items(playlist_id, additional_types=['track'])
    tracks = []
    while results:
        for item in results["items"]:
            track = item["track"]
            tracks.append({
                "id": track["id"],
                "added_at": item["added_at"]
            })
        if results["next"]:
            results = sp.next(results)
        else:
            results = None

    return tracks

def merge_tracks(tracks_a, tracks_b):
    all_tracks = tracks_a + tracks_b
    all_tracks.sort(key=lambda x: x["added_at"])

    return all_tracks

playlist_a_url = input("First playlist URL: ")
playlist_b_url = input("Second playlist URL: ")
new_playlist_title = input("Name for the new playlist: ")

tracks_a = get_tracks(playlist_a_url)
tracks_b = get_tracks(playlist_b_url)

merged_tracks = merge_tracks(tracks_a, tracks_b)

user_id = sp.me()["id"]
new_playlist = sp.user_playlist_create(user_id, new_playlist_title, public=False)

track_ids = [t["id"] for t in merged_tracks]
for i in range(0, len(track_ids), 100): # Spotify API only allows adding up to 100 tracks at a time
    sp.playlist_add_items(new_playlist["id"], track_ids[i:i+100])

print("Playlist merged:", new_playlist["external_urls"]["spotify"])
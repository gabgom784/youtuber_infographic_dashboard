from flask import Flask, request, jsonify, render_template, send_from_directory, send_file
from flask_cors import CORS

import requests
import os

import pandas as pd
import sqlite3
from io import BytesIO

from dotenv import load_dotenv


app = Flask(__name__)
CORS(app)  #This part is needed to connect to the frontend apparently.

print("I love pie")

YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")

@app.route("/")
def index():
    return send_from_directory("../frontend", "index.html")

@app.route("/style.css")
def style():
    return send_from_directory("../frontend", "style.css")

@app.route("/script.js")
def script():
    return send_from_directory("../frontend", "script.js")


@app.route("/api/youtuber/<string:youtuber_name>/stats", methods = ["GET"])
def get_stats(youtuber_name):
    search_url = f"https://www.googleapis.com/youtube/v3/search?part=id&type=channel&q={youtuber_name}&key={YOUTUBE_API_KEY}"
    search_response = requests.get(search_url).json()

    print(search_response)


    if "items" not in search_response or len(search_response["items"]) == 0:
        return jsonify({"error": "Youtuber not found"}), 404
    

    youtuber_id = search_response["items"][0]["id"]["channelId"]

    #Now I can get the statistics
    stats_url = f"https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics&id={youtuber_id}&key={YOUTUBE_API_KEY}"
    stats_response = requests.get(stats_url).json()

    if "items" not in stats_response or len(stats_response["items"]) == 0:
        return jsonify({"error": "Channel stats not found"}), 404
    
    stats_item = stats_response["items"][0]
    snippet = stats_item["snippet"]
    stats = stats_item["statistics"]

    return jsonify({
        "youtuber_name": youtuber_name,
        "description": snippet.get("description", "No description"),
        "thumbnail": snippet["thumbnails"]["default"]["url"],
        "subscribers": stats.get("subscriberCount", "N/A"),
        "views": stats.get("viewCount", "N/A"),
        "videos": stats.get("videoCount", "N/A"),
        "country": snippet.get("country", "Unknown")
    })

@app.route("/api/youtuber/<string:youtuber_name>/latest_videos", methods=["GET"])
def get_latest_videos(youtuber_name):
    search_url = f"https://www.googleapis.com/youtube/v3/search?part=id&type=channel&q={youtuber_name}&key={YOUTUBE_API_KEY}"
    search_response = requests.get(search_url).json()


    if "items" not in search_response or len(search_response["items"]) == 0:
        return jsonify({"error": "Youtuber not found"}), 404
    

    youtuber_id = search_response["items"][0]["id"]["channelId"]
    videos_url = f"https://www.googleapis.com/youtube/v3/search?part=snippet&channelId={youtuber_id}&order=date&maxResults=8&key={YOUTUBE_API_KEY}"
    videos_response = requests.get(videos_url).json()

    if(len(videos_response) == 0):
        return jsonify({"error": "Videos for the youtuber are not found"}), 404
    
    latest_videos = []
    for video in videos_response["items"]:
        video_data = {
            "title": video["snippet"]["title"],
            "videoId": video["id"]["videoId"],
            "thumbnail": video["snippet"]["thumbnails"]["medium"]["url"],
            "publishedAt": video["snippet"]["publishedAt"]
        }
        latest_videos.append(video_data)
    
    return jsonify(latest_videos)

@app.route("/api/youtuber/<string:youtuber_name>/top_video", methods=["GET"])
def get_top_video(youtuber_name):
    search_url = f"https://www.googleapis.com/youtube/v3/search?part=id&type=channel&q={youtuber_name}&key={YOUTUBE_API_KEY}"
    search_response = requests.get(search_url).json()


    if "items" not in search_response or len(search_response["items"]) == 0:
        return jsonify({"error": "Youtuber not found"}), 404
    

    youtuber_id = search_response["items"][0]["id"]["channelId"]

    #This is to get the 50 most recent videos
    videos_url = videos_url = f"https://www.googleapis.com/youtube/v3/search?part=id&channelId={youtuber_id}&maxResults=50&order=date&type=video&key={YOUTUBE_API_KEY}"
    videos_response = requests.get(videos_url).json()
    
    if(len(videos_response["items"]) == 0):
        return jsonify({"error": "Videos for the youtuber are not found"}), 404
    
    video_ids = [item["id"]["videoId"] for item in videos_response["items"]]

    #Now we have to get the statistics for each of these videos
    stats_url = f"https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics&id={','.join(video_ids)}&key={YOUTUBE_API_KEY}"
    stats_response = requests.get(stats_url).json()

    if(len(stats_response["items"]) == 0):
        return jsonify({"error": "Could not fetch video stats"}), 404

    #Now, I can get the top video
    top_video = max(stats_response["items"], key = lambda x: int(x["statistics"]["viewCount"]))

    top_video_data = {
        "title": top_video["snippet"]["title"],
        "videoId": top_video["id"],
        "thumbnail": top_video["snippet"]["thumbnails"]["medium"]["url"],
        "publishedAt": top_video["snippet"]["publishedAt"]
    }

    return jsonify(top_video_data)


@app.route("/api/youtuber/<string:youtuber_name>/export_stats", methods=["GET"])
def export_stats(youtuber_name):
    search_url = f"https://www.googleapis.com/youtube/v3/search?part=id&type=channel&q={youtuber_name}&key={YOUTUBE_API_KEY}"
    search_response = requests.get(search_url).json()


    if "items" not in search_response or len(search_response["items"]) == 0:
        return jsonify({"error": "Youtuber not found"}), 404
    

    youtuber_id = search_response["items"][0]["id"]["channelId"]

    #Now I can get the statistics
    stats_url = f"https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics&id={youtuber_id}&key={YOUTUBE_API_KEY}"
    stats_response = requests.get(stats_url).json()

    if "items" not in stats_response or len(stats_response["items"]) == 0:
        return jsonify({"error": "Channel stats not found"}), 404
    
    stats_item = stats_response["items"][0]
    snippet = stats_item["snippet"]
    stats = stats_item["statistics"]

    export_data = {
        "youtuber_name": youtuber_name,
        "description": snippet.get("description", "No description"),
        "thumbnail": snippet["thumbnails"]["default"]["url"],
        "subscribers": stats.get("subscriberCount", "N/A"),
        "views": stats.get("viewCount", "N/A"),
        "videos": stats.get("videoCount", "N/A")
    }


    #Get the stats for the latest 20 videos as well.
    videos_url = f"https://www.googleapis.com/youtube/v3/search?part=id&channelId={youtuber_id}&maxResults=20&order=date&type=video&key={YOUTUBE_API_KEY}"
    videos_response = requests.get(videos_url).json()
    video_ids = [item["id"]["videoId"] for item in videos_response.get("items", [])]

    if not video_ids:
        return jsonify({"error": "No videos found"}), 404

    stats_url = f"https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics&id={','.join(video_ids)}&key={YOUTUBE_API_KEY}"
    stats_response = requests.get(stats_url).json()

    video_data_list = []
    for video in stats_response.get("items", []):
        snippet = video["snippet"]
        stats = video["statistics"]
        video_data_list.append({
            "title": snippet["title"],
            "videoId": video["id"],
            "publishedAt": snippet["publishedAt"],
            "views": stats.get("viewCount", "N/A"),
            "likes": stats.get("likeCount", "N/A"),
            "comments": stats.get("commentCount", "N/A"),
            "thumbnail": snippet["thumbnails"]["default"]["url"]
        })
    df_videos = pd.DataFrame(video_data_list)

    # Here I am sending the data to the data as an excel sheet
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        export_data = pd.DataFrame([export_data])
        export_data.to_excel(writer, index=False, sheet_name="Channel Info")
        df_videos.to_excel(writer, index=False, sheet_name="Latest Videos")

    output.seek(0)

    return send_file(
        output,
        download_name=f"{youtuber_name}_all_stats.xlsx",
        as_attachment=True
    )

@app.route("/api/youtuber/<string:youtuber_name>/latest_videos_stats", methods=["GET"])
def get_latest_video_stats(youtuber_name):
    search_url = f"https://www.googleapis.com/youtube/v3/search?part=id&type=channel&q={youtuber_name}&key={YOUTUBE_API_KEY}"
    search_response = requests.get(search_url).json()


    if "items" not in search_response or len(search_response["items"]) == 0:
        return jsonify({"error": "Youtuber not found"}), 404
    

    youtuber_id = search_response["items"][0]["id"]["channelId"]
    videos_url = f"https://www.googleapis.com/youtube/v3/search?part=id&channelId={youtuber_id}&maxResults=20&order=date&type=video&key={YOUTUBE_API_KEY}"
    videos_response = requests.get(videos_url).json()
    video_ids = [item["id"]["videoId"] for item in videos_response.get("items", [])]

    if not video_ids:
        return jsonify({"error": "No videos found"}), 404

    stats_url = f"https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics&id={','.join(video_ids)}&key={YOUTUBE_API_KEY}"
    stats_response = requests.get(stats_url).json()

    video_data_list = []
    for video in stats_response.get("items", []):
        snippet = video["snippet"]
        stats = video["statistics"]
        video_data_list.append({
            "title": snippet["title"],
            "videoId": video["id"],
            "publishedAt": snippet["publishedAt"],
            "views": stats.get("viewCount", "N/A"),
            "likes": stats.get("likeCount", "N/A"),
            "comments": stats.get("commentCount", "N/A"),
            "thumbnail": snippet["thumbnails"]["default"]["url"]
        })
    
    return jsonify(video_data_list)


def init_db():
    conn = sqlite3.connect("youtubers.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS saved_youtubers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE
        )
    """)
    conn.commit()
    conn.close()

def get_db_connection():
    conn = sqlite3.connect("youtubers.db")
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/api/saved_youtubers", methods=["GET"])
def get_saved_youtubers():
    conn = get_db_connection()
    request = conn.execute("SELECT name FROM saved_youtubers").fetchall()
    conn.close()
    return jsonify([youtuber["name"] for youtuber in request])

@app.route("/api/saved_youtubers", methods=["POST"])
def save_youtuber():
    data = request.json
    name = data.get("name")
    conn = get_db_connection()
    
    cursor = conn.execute("SELECT * FROM saved_youtubers WHERE name = ?", (name,))
    already_existing = cursor.fetchone()
    if(already_existing):
        return jsonify({"error": f'Youtuber {name} has already been saved'}), 409
    
    conn.execute("INSERT INTO saved_youtubers (name) VALUES (?)", (name, ))
    conn.commit()
    conn.close()
    return jsonify({"status": "saved youtuber", "name": name})


@app.route("/api/delete_saved_youtubers/<name>", methods=["DELETE"])
def delete_youtuber(name):
    conn = get_db_connection()
    
    cursor = conn.execute("SELECT * FROM saved_youtubers WHERE name = ?", (name,))
    already_existing = cursor.fetchone()
    if(already_existing):
        conn.execute("DELETE FROM saved_youtubers WHERE (name) = ?", (name, ))
    conn.commit()
    conn.close()
    return jsonify({"status": "deleted youtuber", "name": name})



if __name__ == "__main__":
    init_db()
    print(app.url_map)
    app.run(debug=True)

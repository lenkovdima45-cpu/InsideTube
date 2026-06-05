from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from googleapiclient.discovery import build
import os

app = FastAPI()

# Разрешаем запросы с любого фронтенда (при деплое замени "*" на свой домен)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

YT_API_KEY = os.getenv("YT_API_KEY", "ВАШ_КЛЮЧ_СЮДА")
youtube = build("youtube", "v3", developerKey=YT_API_KEY)


@app.get("/comments")
def get_comments(video_id: str, max_results: int = 100):
    """
    GET /comments?video_id=dQw4w9WgXcQ&max_results=100
    Возвращает список комментариев к видео.
    """
    try:
        request = youtube.commentThreads().list(
            part="snippet",
            videoId=video_id,
            maxResults=min(max_results, 200),
            textFormat="plainText",
            order="relevance",
        )
        response = request.execute()
        comments = [
            item["snippet"]["topLevelComment"]["snippet"]["textDisplay"]
            for item in response.get("items", [])
        ]
        return {"video_id": video_id, "count": len(comments), "comments": comments}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/health")
def health():
    return {"status": "ok"}

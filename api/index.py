from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse
from youtube_comment_downloader import YoutubeCommentDownloader, SORT_BY_POPULAR
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

app = FastAPI()

analyzer = SentimentIntensityAnalyzer()


def classify_sentiment(text):
    score = analyzer.polarity_scores(text)["compound"]

    if score >= 0.05:
        return "Positive"
    elif score <= -0.05:
        return "Negative"
    else:
        return "Neutral"


@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>YouTube Comment Analysis</title>
        <style>
            body {
                font-family: Arial;
                max-width: 800px;
                margin: 60px auto;
                padding: 20px;
                text-align: center;
            }

            input {
                width: 70%;
                padding: 12px;
                font-size: 16px;
            }

            button {
                padding: 12px 20px;
                font-size: 16px;
                cursor: pointer;
            }

            .result {
                margin-top: 30px;
            }
        </style>
    </head>

    <body>

        <h1>YouTube Comment Sentiment Analysis</h1>

        <p>Enter a YouTube video URL below:</p>

        <input
            id="url"
            type="text"
            placeholder="https://www.youtube.com/watch?v=..."
        >

        <button onclick="analyze()">Analyze</button>

        <div class="result" id="result"></div>

        <script>

        async function analyze() {

            const url =
                document.getElementById("url").value;

            const result =
                document.getElementById("result");

            if (!url) {
                result.innerHTML =
                    "<p>Please enter a YouTube URL.</p>";
                return;
            }

            result.innerHTML =
                "<p>Analyzing comments...</p>";

            try {

                const response =
                    await fetch(
                        "/analyze?url=" +
                        encodeURIComponent(url)
                    );

                const data =
                    await response.json();

                if (!response.ok) {

                    result.innerHTML =
                        "<p>Error: " +
                        (data.detail || "Analysis failed") +
                        "</p>";

                    return;
                }

                result.innerHTML = `
                    <h2>Results</h2>

                    <p>
                    Total Comments:
                    <b>${data.total_comments}</b>
                    </p>

                    <p>
                    Positive:
                    <b>
                    ${data.positive}
                    (${data.positive_percentage}%)
                    </b>
                    </p>

                    <p>
                    Neutral:
                    <b>
                    ${data.neutral}
                    (${data.neutral_percentage}%)
                    </b>
                    </p>

                    <p>
                    Negative:
                    <b>
                    ${data.negative}
                    (${data.negative_percentage}%)
                    </b>
                    </p>
                `;

            } catch (error) {

                result.innerHTML =
                    "<p>Something went wrong.</p>";

            }
        }

        </script>

    </body>
    </html>
    """


@app.get("/analyze")
def analyze_youtube_comments(
    url: str = Query(...)
):

    try:

        downloader = YoutubeCommentDownloader()

        comments = []

        for comment in downloader.get_comments_from_url(
            url,
            sort_by=SORT_BY_POPULAR
        ):

            text = comment.get("text", "")

            if text:
                comments.append(text)

            if len(comments) >= 100:
                break

        if len(comments) == 0:
            return {
                "error": "No comments found"
            }

        positive = 0
        neutral = 0
        negative = 0

        for comment in comments:

            sentiment =
                classify_sentiment(comment)

            if sentiment == "Positive":
                positive += 1

            elif sentiment == "Negative":
                negative += 1

            else:
                neutral += 1

        total = len(comments)

        return {

            "total_comments": total,

            "positive": positive,
            "neutral": neutral,
            "negative": negative,

            "positive_percentage":
                round((positive / total) * 100, 2),

            "neutral_percentage":
                round((neutral / total) * 100, 2),

            "negative_percentage":
                round((negative / total) * 100, 2)
        }

    except Exception as e:

        return {
            "error": str(e)
        }

import requests
import json
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"status": "ok", "service": "poly-proxy"}

@app.get("/event/{slug}")
def get_event(slug: str):
    try:
        r = requests.get(
            f"https://gamma-api.polymarket.com/events/slug/{slug}",
            timeout=10
        )
        data = r.json()
        if isinstance(data, list):
            data = data[0]
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/price/{token_id}")
def get_price(token_id: str):
    try:
        r = requests.get(
            "https://clob.polymarket.com/midpoint",
            params={"token_id": token_id},
            timeout=10
        )
        return r.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/markets/{slug}")
def get_markets(slug: str):
    try:
        r = requests.get(
            f"https://gamma-api.polymarket.com/events/slug/{slug}",
            timeout=10
        )
        data = r.json()
        if isinstance(data, list):
            data = data[0]

        markets_out = []
        for market in data.get("markets", []):
            token_ids = market.get("clobTokenIds", "[]")
            outcomes = market.get("outcomes", "[]")
            if isinstance(token_ids, str):
                token_ids = json.loads(token_ids)
            if isinstance(outcomes, str):
                outcomes = json.loads(outcomes)

            prices = []
            for outcome, token_id in zip(outcomes, token_ids):
                try:
                    pr = requests.get(
                        "https://clob.polymarket.com/midpoint",
                        params={"token_id": token_id},
                        timeout=5
                    )
                    mid = pr.json().get("mid")
                except:
                    mid = None
                prices.append({"outcome": outcome, "mid": mid, "token_id": token_id})

            markets_out.append({
                "question": market.get("question"),
                "prices": prices
            })

        return {"title": data.get("title"), "markets": markets_out}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

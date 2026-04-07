"""
Tinder API client using the unofficial reverse-engineered API.
Requires a valid auth token from an active Tinder account.
"""
import time
import random
from typing import Any
import requests
from .config import config


class TinderProfile:
    def __init__(self, data: dict):
        self.user_id: str = data.get("_id", "")
        self.name: str = data.get("name", "Unknown")
        self.age: int = self._calc_age(data.get("birth_date", ""))
        self.bio: str = data.get("bio", "")
        self.photos: list[str] = [p["url"] for p in data.get("photos", [])]
        self.distance_mi: int = data.get("distance_mi", 0)
        self.jobs: list[str] = [
            j.get("company", {}).get("name", "") or j.get("title", {}).get("name", "")
            for j in data.get("jobs", [])
        ]
        self.schools: list[str] = [s.get("name", "") for s in data.get("schools", [])]
        self.interests: list[str] = [
            i.get("name", "") for i in data.get("user_interests", {}).get("selected_interests", [])
        ]

    def _calc_age(self, birth_date: str) -> int:
        if not birth_date:
            return 0
        try:
            from datetime import date, datetime
            bd = datetime.fromisoformat(birth_date.replace("Z", "+00:00"))
            today = date.today()
            return today.year - bd.year - ((today.month, today.day) < (bd.month, bd.day))
        except Exception:
            return 0

    def summary(self) -> str:
        parts = [f"{self.name}, {self.age}"]
        if self.distance_mi:
            parts.append(f"{self.distance_mi} miles away")
        if self.jobs:
            parts.append(f"Works as: {', '.join(filter(None, self.jobs))}")
        if self.schools:
            parts.append(f"Studied at: {', '.join(filter(None, self.schools))}")
        if self.interests:
            parts.append(f"Interests: {', '.join(self.interests)}")
        if self.bio:
            parts.append(f'Bio: "{self.bio}"')
        return "\n".join(parts)


class TinderMatch:
    def __init__(self, data: dict):
        self.match_id: str = data.get("id", "")
        self.person = TinderProfile(data.get("person", {}))
        self.messages: list[dict] = data.get("messages", [])
        self.last_activity: str = data.get("last_activity_date", "")

    def last_message(self) -> dict | None:
        return self.messages[-1] if self.messages else None


class TinderAPI:
    def __init__(self):
        self.token = config.TINDER_TOKEN
        self.base_url = config.TINDER_BASE_URL
        self.session = requests.Session()
        self.session.headers.update({
            "X-Auth-Token": self.token,
            "Content-Type": "application/json",
            "User-Agent": "Tinder/13.21.0 (iPhone; iOS 16.0; Scale/3.00)",
            "app-version": "5765",
            "platform": "ios",
            "os_version": "16000001",
            "Accept": "application/json",
        })

    def _request(self, method: str, path: str, **kwargs) -> Any:
        url = f"{self.base_url}{path}"
        resp = self.session.request(method, url, **kwargs)
        resp.raise_for_status()
        return resp.json()

    def get_recommendations(self) -> list[TinderProfile]:
        """Fetch a batch of profile recommendations."""
        data = self._request("GET", "/v2/recs/core")
        results = data.get("data", {}).get("results", [])
        profiles = []
        for r in results:
            if r.get("type") == "user":
                profiles.append(TinderProfile(r.get("user", {})))
        return profiles

    def like(self, user_id: str) -> dict:
        """Like a profile. Returns match info if it's a match."""
        # Small delay to mimic human behavior
        time.sleep(random.uniform(0.5, 1.5))
        return self._request("GET", f"/like/{user_id}")

    def pass_(self, user_id: str) -> dict:
        """Pass on a profile."""
        time.sleep(random.uniform(0.3, 0.8))
        return self._request("GET", f"/pass/{user_id}")

    def superlike(self, user_id: str) -> dict:
        """Super like a profile."""
        time.sleep(random.uniform(0.5, 1.5))
        return self._request("POST", f"/like/{user_id}/super")

    def get_matches(self, count: int = 60, page_token: str = "") -> list[TinderMatch]:
        """Fetch matches, optionally paginated."""
        params: dict = {"count": count, "message": 1}
        if page_token:
            params["page_token"] = page_token
        data = self._request("GET", "/v2/matches", params=params)
        matches_data = data.get("data", {}).get("matches", [])
        return [TinderMatch(m) for m in matches_data]

    def send_message(self, match_id: str, message: str) -> dict:
        """Send a message to a match."""
        return self._request("POST", f"/user/matches/{match_id}", json={"message": message})

    def get_self_profile(self) -> dict:
        """Fetch your own profile."""
        return self._request("GET", "/profile")

    def update_profile(self, updates: dict) -> dict:
        """Update your profile fields (bio, job, school, etc.)."""
        return self._request("POST", "/profile", json=updates)

    def update_bio(self, bio: str) -> dict:
        """Convenience method to update just the bio."""
        return self.update_profile({"bio": bio})

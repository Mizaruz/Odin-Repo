"""
Auto-swiper: fetch recommendations and like/pass using Claude analysis
or a simple like-rate heuristic.
"""
import random
import anthropic
from rich.console import Console
from rich.table import Table

from .config import config
from .tinder_api import TinderAPI, TinderProfile

console = Console()


class Swiper:
    def __init__(self):
        self.api = TinderAPI()
        self.claude = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)

    def _ai_should_like(self, profile: TinderProfile) -> tuple[bool, str]:
        """
        Ask Claude to decide whether to like this profile.
        Returns (should_like, reasoning).
        """
        summary = profile.summary()
        if not summary.strip():
            return random.random() < config.DEFAULT_LIKE_RATE, "No profile info"

        response = self.claude.messages.create(
            model=config.CLAUDE_MODEL,
            max_tokens=256,
            thinking={"type": "adaptive"},
            system=(
                f"You are helping {config.YOUR_NAME} decide whether to like someone on Tinder. "
                f"About {config.YOUR_NAME}: {config.YOUR_BIO} "
                f"They're looking for: {config.TARGET_AUDIENCE}. "
                "Respond with LIKE or PASS followed by a brief reason (one sentence)."
            ),
            messages=[{"role": "user", "content": f"Profile:\n{summary}"}],
        )

        text = next(
            (b.text for b in response.content if b.type == "text"), "LIKE no reason"
        )
        should_like = text.upper().startswith("LIKE")
        reason = text.split("\n")[0]
        return should_like, reason

    def run(self, count: int | None = None) -> dict:
        """
        Run the swiper for `count` swipes (defaults to config.MAX_SWIPES).
        Returns a summary dict.
        """
        max_swipes = count or config.MAX_SWIPES
        likes = 0
        passes = 0
        matches = 0

        console.print(f"\n[bold cyan]Starting swiper — up to {max_swipes} swipes[/bold cyan]")
        console.print(
            f"Mode: {'[green]AI analysis[/green]' if config.AI_SWIPE_ANALYSIS else '[yellow]random rate[/yellow]'}"
        )

        table = Table("Name", "Age", "Decision", "Reason", show_lines=False)

        swipe_count = 0
        while swipe_count < max_swipes:
            profiles = self.api.get_recommendations()
            if not profiles:
                console.print("[yellow]No more recommendations available.[/yellow]")
                break

            for profile in profiles:
                if swipe_count >= max_swipes:
                    break

                if config.AI_SWIPE_ANALYSIS:
                    should_like, reason = self._ai_should_like(profile)
                else:
                    should_like = random.random() < config.DEFAULT_LIKE_RATE
                    reason = "rate-based"

                if should_like:
                    result = self.api.like(profile.user_id)
                    likes += 1
                    is_match = result.get("match", False)
                    if is_match:
                        matches += 1
                        decision = "[bold green]LIKE ✓ MATCH![/bold green]"
                    else:
                        decision = "[green]LIKE[/green]"
                else:
                    self.api.pass_(profile.user_id)
                    passes += 1
                    decision = "[red]PASS[/red]"

                table.add_row(
                    profile.name,
                    str(profile.age) if profile.age else "?",
                    decision,
                    reason[:60],
                )
                swipe_count += 1

        console.print(table)
        console.print(
            f"\n[bold]Summary:[/bold] {likes} liked, {passes} passed, [green]{matches} new matches[/green]"
        )
        return {"likes": likes, "passes": passes, "matches": matches}

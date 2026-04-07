"""
Profile curation: view, improve, and update your Tinder profile using Claude.
"""
import anthropic
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, Prompt

from .config import config
from .tinder_api import TinderAPI

console = Console()


class ProfileManager:
    def __init__(self):
        self.api = TinderAPI()
        self.claude = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)

    def show_profile(self) -> dict:
        """Display your current Tinder profile."""
        profile = self.api.get_self_profile()
        user = profile.get("account", {}) or profile

        name = user.get("name", "Unknown")
        bio = user.get("bio", "(no bio)")
        age = user.get("age", "?")
        jobs = [
            j.get("company", {}).get("name", "") or j.get("title", {}).get("name", "")
            for j in user.get("jobs", [])
        ]
        schools = [s.get("name", "") for s in user.get("schools", [])]
        interests = [
            i.get("name", "")
            for i in user.get("user_interests", {}).get("selected_interests", [])
        ]

        console.print(
            Panel(
                f"[bold]{name}[/bold], {age}\n\n"
                f"[cyan]Bio:[/cyan] {bio}\n\n"
                f"[cyan]Jobs:[/cyan] {', '.join(filter(None, jobs)) or 'not set'}\n"
                f"[cyan]Schools:[/cyan] {', '.join(filter(None, schools)) or 'not set'}\n"
                f"[cyan]Interests:[/cyan] {', '.join(interests) or 'not set'}",
                title="[bold blue]Your Tinder Profile[/bold blue]",
            )
        )
        return profile

    def improve_bio(self, auto_apply: bool = False) -> str | None:
        """
        Use Claude to generate an improved bio. Optionally auto-applies it.
        Returns the new bio if applied, None otherwise.
        """
        profile = self.api.get_self_profile()
        user = profile.get("account", {}) or profile
        current_bio = user.get("bio", "")
        name = user.get("name", config.YOUR_NAME)
        jobs = [
            j.get("company", {}).get("name", "") or j.get("title", {}).get("name", "")
            for j in user.get("jobs", [])
        ]
        schools = [s.get("name", "") for s in user.get("schools", [])]
        interests = [
            i.get("name", "")
            for i in user.get("user_interests", {}).get("selected_interests", [])
        ]

        context = (
            f"Name: {name}\n"
            f"Jobs: {', '.join(filter(None, jobs)) or 'not provided'}\n"
            f"Schools: {', '.join(filter(None, schools)) or 'not provided'}\n"
            f"Interests: {', '.join(interests) or 'not provided'}\n"
            f"Current bio: {current_bio or '(empty)'}\n\n"
            f"Additional context from user: {config.YOUR_BIO}"
        )

        response = self.claude.messages.create(
            model=config.CLAUDE_MODEL,
            max_tokens=512,
            thinking={"type": "adaptive"},
            system=(
                "You are a dating profile expert. Write a compelling Tinder bio. "
                f"Target: {config.TARGET_AUDIENCE or 'someone compatible'}. "
                f"Tone: {config.CHAT_STYLE}. "
                "Requirements: max 300 characters, authentic, specific (not generic), "
                "shows personality, ends on something interesting. "
                "Output only the bio text, nothing else."
            ),
            messages=[
                {"role": "user", "content": f"Write an improved bio based on:\n{context}"}
            ],
        )

        new_bio = next(
            (b.text for b in response.content if b.type == "text"), ""
        ).strip()

        console.print("\n[bold cyan]Generated bio:[/bold cyan]")
        console.print(Panel(new_bio, expand=False))
        console.print(f"[dim]({len(new_bio)} characters)[/dim]")

        if current_bio:
            console.print(f"\n[dim]Current bio: {current_bio}[/dim]")

        if auto_apply or Confirm.ask("\nApply this bio to your profile?"):
            self.api.update_bio(new_bio)
            console.print("[green]Bio updated![/green]")
            return new_bio

        return None

    def generate_bio_variants(self, count: int = 3) -> list[str]:
        """Generate multiple bio options for you to choose from."""
        profile = self.api.get_self_profile()
        user = profile.get("account", {}) or profile
        name = user.get("name", config.YOUR_NAME)
        interests = [
            i.get("name", "")
            for i in user.get("user_interests", {}).get("selected_interests", [])
        ]

        context = (
            f"Name: {name}, Interests: {', '.join(interests) or 'not provided'}\n"
            f"Additional context: {config.YOUR_BIO}"
        )

        response = self.claude.messages.create(
            model=config.CLAUDE_MODEL,
            max_tokens=1024,
            thinking={"type": "adaptive"},
            system=(
                f"You are a dating profile expert. Generate {count} distinct Tinder bio variants. "
                f"Target: {config.TARGET_AUDIENCE or 'compatible match'}. "
                "Styles: witty, sincere, adventurous (one each). "
                "Max 300 chars each. Number them 1., 2., 3. Output only the bios."
            ),
            messages=[
                {"role": "user", "content": f"Generate {count} bio variants based on:\n{context}"}
            ],
        )

        raw = next((b.text for b in response.content if b.type == "text"), "")
        variants = []
        for line in raw.split("\n"):
            line = line.strip()
            if line and line[0].isdigit() and line[1] in ".):":
                bio = line[2:].strip()
                if bio:
                    variants.append(bio)

        console.print(f"\n[bold cyan]{len(variants)} bio variants generated:[/bold cyan]")
        for i, variant in enumerate(variants, 1):
            console.print(Panel(variant, title=f"Option {i}", expand=False))

        if variants:
            choice = Prompt.ask(
                "Apply which option? (number, or press Enter to skip)",
                default="",
            )
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(variants):
                    self.api.update_bio(variants[idx])
                    console.print(f"[green]Bio option {choice} applied![/green]")

        return variants

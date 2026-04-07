"""
AI-powered chat: generate opening messages and reply to matches using Claude.
"""
import anthropic
from rich.console import Console
from rich.panel import Panel

from .config import config
from .tinder_api import TinderAPI, TinderMatch

console = Console()

SYSTEM_PROMPT = """\
You are {name}, chatting on Tinder. Your bio: {bio}
Style: {style}

Rules:
- Keep messages short and natural (1-3 sentences max)
- Be {style} — not generic or copy-paste feeling
- Reference something specific from their profile when possible
- Never be crude or disrespectful
- Don't ask multiple questions at once
- Do not use emojis excessively (0-1 per message)
- Output only the message text, nothing else
"""


class Chatter:
    def __init__(self):
        self.api = TinderAPI()
        self.claude = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)

    def _build_system(self) -> str:
        return SYSTEM_PROMPT.format(
            name=config.YOUR_NAME or "me",
            bio=config.YOUR_BIO or "just someone on Tinder",
            style=config.CHAT_STYLE,
        )

    def _generate_opener(self, match: TinderMatch) -> str:
        """Generate an opening message for a match with no conversation yet."""
        profile_summary = match.person.summary()
        response = self.claude.messages.create(
            model=config.CLAUDE_MODEL,
            max_tokens=150,
            thinking={"type": "adaptive"},
            system=self._build_system(),
            messages=[
                {
                    "role": "user",
                    "content": (
                        f"Write an opening message to this new match.\n\nProfile:\n{profile_summary}"
                    ),
                }
            ],
        )
        return next((b.text for b in response.content if b.type == "text"), "Hey!").strip()

    def _generate_reply(self, match: TinderMatch) -> str:
        """Generate a reply given the conversation history."""
        profile_summary = match.person.summary()

        # Build conversation history for Claude
        history = []
        for msg in match.messages:
            # Tinder message: if from == match person's id, it's "user" to us
            if msg.get("from") == match.person.user_id:
                history.append({"role": "user", "content": msg.get("message", "")})
            else:
                history.append({"role": "assistant", "content": msg.get("message", "")})

        if not history:
            return self._generate_opener(match)

        # Ensure conversation starts with user role for the API
        if history[0]["role"] == "assistant":
            history.insert(0, {"role": "user", "content": f"[match profile: {profile_summary}]"})

        history.append({"role": "user", "content": "Write your next reply."})

        response = self.claude.messages.create(
            model=config.CLAUDE_MODEL,
            max_tokens=150,
            thinking={"type": "adaptive"},
            system=self._build_system() + f"\n\nTheir profile:\n{profile_summary}",
            messages=history,
        )
        return next((b.text for b in response.content if b.type == "text"), "").strip()

    def send_openers(self, limit: int = 10) -> int:
        """Send opening messages to matches that have no messages yet."""
        matches = self.api.get_matches(count=60)
        unopened = [m for m in matches if not m.messages][:limit]

        if not unopened:
            console.print("[yellow]No unopened matches found.[/yellow]")
            return 0

        console.print(f"\n[bold cyan]Sending openers to {len(unopened)} matches[/bold cyan]")
        sent = 0
        for match in unopened:
            message = self._generate_opener(match)
            self.api.send_message(match.match_id, message)
            console.print(
                Panel(
                    f"[bold]{match.person.name}[/bold]\n\n{message}",
                    title="[green]Opener sent[/green]",
                    expand=False,
                )
            )
            sent += 1

        return sent

    def reply_to_messages(self, limit: int = 20) -> int:
        """Reply to matches where the last message is from them."""
        matches = self.api.get_matches(count=60)
        needs_reply = []

        for match in matches:
            last = match.last_message()
            if last and last.get("from") == match.person.user_id:
                needs_reply.append(match)

        needs_reply = needs_reply[:limit]

        if not needs_reply:
            console.print("[yellow]No messages waiting for a reply.[/yellow]")
            return 0

        console.print(f"\n[bold cyan]Replying to {len(needs_reply)} conversations[/bold cyan]")
        sent = 0
        for match in needs_reply:
            reply = self._generate_reply(match)
            self.api.send_message(match.match_id, reply)
            last_msg = match.last_message()
            console.print(
                Panel(
                    f"[bold]{match.person.name}:[/bold] {last_msg.get('message', '') if last_msg else ''}\n"
                    f"[bold]You:[/bold] {reply}",
                    title="[green]Reply sent[/green]",
                    expand=False,
                )
            )
            sent += 1

        return sent

    def show_matches(self) -> None:
        """Display current matches and conversation status."""
        matches = self.api.get_matches(count=30)
        if not matches:
            console.print("[yellow]No matches found.[/yellow]")
            return

        console.print(f"\n[bold cyan]Your matches ({len(matches)})[/bold cyan]\n")
        for match in matches:
            last = match.last_message()
            if last:
                sender = "Them" if last.get("from") == match.person.user_id else "You"
                preview = f"{sender}: {last.get('message', '')[:60]}"
                status = "[yellow]awaiting reply[/yellow]" if sender == "Them" else "[dim]you replied[/dim]"
            else:
                preview = "[dim]no messages yet[/dim]"
                status = "[blue]unopened[/blue]"

            console.print(f"  [bold]{match.person.name}[/bold] — {preview}  {status}")

#!/usr/bin/env python3
"""
Tinder Bot — CLI entry point

Commands:
  swipe       Auto-swipe on recommendations
  chat        Manage conversations (openers & replies)
  profile     View and curate your profile
"""
import click
from rich.console import Console
from tinder_bot.config import config

console = Console()


@click.group()
def cli():
    """Tinder automation bot powered by Claude."""
    pass


# ── Swipe commands ──────────────────────────────────────────────────────────

@cli.command()
@click.option("--count", "-n", default=None, type=int, help="Number of swipes (default: MAX_SWIPES from .env)")
@click.option("--no-ai", is_flag=True, help="Skip AI analysis, use random like-rate instead")
def swipe(count, no_ai):
    """Auto-swipe on recommendations."""
    config.validate()
    if no_ai:
        config.AI_SWIPE_ANALYSIS = False

    from tinder_bot.swiper import Swiper
    Swiper().run(count=count)


# ── Chat commands ───────────────────────────────────────────────────────────

@cli.group()
def chat():
    """Manage conversations with your matches."""
    pass


@chat.command("show")
def chat_show():
    """Show all matches and conversation status."""
    config.validate()
    from tinder_bot.chatter import Chatter
    Chatter().show_matches()


@chat.command("open")
@click.option("--limit", "-l", default=10, help="Max number of openers to send")
def chat_open(limit):
    """Send opening messages to new matches."""
    config.validate()
    from tinder_bot.chatter import Chatter
    sent = Chatter().send_openers(limit=limit)
    console.print(f"\n[green]Sent {sent} opening messages.[/green]")


@chat.command("reply")
@click.option("--limit", "-l", default=20, help="Max number of replies to send")
def chat_reply(limit):
    """Reply to matches that have messaged you."""
    config.validate()
    from tinder_bot.chatter import Chatter
    sent = Chatter().reply_to_messages(limit=limit)
    console.print(f"\n[green]Sent {sent} replies.[/green]")


@chat.command("auto")
@click.option("--openers", default=10)
@click.option("--replies", default=20)
def chat_auto(openers, replies):
    """Send openers AND replies in one go."""
    config.validate()
    from tinder_bot.chatter import Chatter
    c = Chatter()
    sent_open = c.send_openers(limit=openers)
    sent_reply = c.reply_to_messages(limit=replies)
    console.print(f"\n[green]Sent {sent_open} openers and {sent_reply} replies.[/green]")


# ── Profile commands ─────────────────────────────────────────────────────────

@cli.group()
def profile():
    """View and curate your Tinder profile."""
    pass


@profile.command("show")
def profile_show():
    """Display your current profile."""
    config.validate()
    from tinder_bot.profile_manager import ProfileManager
    ProfileManager().show_profile()


@profile.command("bio")
@click.option("--auto", is_flag=True, help="Apply the generated bio without prompting")
def profile_bio(auto):
    """Generate and optionally apply an improved bio."""
    config.validate()
    from tinder_bot.profile_manager import ProfileManager
    ProfileManager().improve_bio(auto_apply=auto)


@profile.command("variants")
@click.option("--count", "-n", default=3, help="Number of bio variants to generate")
def profile_variants(count):
    """Generate multiple bio options to choose from."""
    config.validate()
    from tinder_bot.profile_manager import ProfileManager
    ProfileManager().generate_bio_variants(count=count)


if __name__ == "__main__":
    cli()

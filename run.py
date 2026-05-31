"""
Manual CLI — run each step on-demand.

Usage:
  python run.py scrape       # Step 1: pull leads from Google Maps via Apify
  python run.py filter       # Step 2: AI-score every raw lead
  python run.py write        # Step 3: write campaigns + send to Slack for approval
  python run.py notify --id <n>  # Re-send a specific campaign to Slack
  python run.py run-all      # Steps 1 → 2 → 3 in one shot
"""

import argparse
import logging
import sys

import db

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s — %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)


def cmd_scrape(_args):
    from modules.scraper import scrape_leads
    n = scrape_leads()
    print(f"\nScraped {n:,} leads into the database.")


def cmd_filter(_args):
    from modules.filter import filter_leads
    n = filter_leads()
    print(f"\n{n:,} leads qualified.")


def cmd_write(_args):
    from modules.writer import write_campaigns
    from modules.slack import send_campaign_for_approval

    n = write_campaigns()
    print(f"\n{n} campaign(s) created.")

    if n:
        conn = db.get_conn()
        c = conn.cursor()
        c.execute("SELECT id FROM campaigns WHERE status = 'draft'")
        draft_ids = [row["id"] for row in c.fetchall()]
        conn.close()

        for cid in draft_ids:
            send_campaign_for_approval(cid)
            print(f"  Campaign {cid} sent to Slack for approval.")


def cmd_notify(args):
    from modules.slack import send_campaign_for_approval
    if not args.id:
        print("Error: --id <campaign_id> is required")
        sys.exit(1)
    send_campaign_for_approval(args.id)
    print(f"Campaign {args.id} sent to Slack.")


def cmd_run_all(_args):
    print("── Step 1: Scraping leads ──────────────────────────────────")
    from modules.scraper import scrape_leads
    scraped = scrape_leads()
    print(f"  {scraped:,} leads scraped\n")

    print("── Step 2: Filtering leads ─────────────────────────────────")
    from modules.filter import filter_leads
    qualified = filter_leads()
    print(f"  {qualified:,} leads qualified\n")

    print("── Step 3: Writing campaigns ───────────────────────────────")
    from modules.writer import write_campaigns
    from modules.slack import send_campaign_for_approval
    created = write_campaigns()
    print(f"  {created} campaign(s) created\n")

    if created:
        conn = db.get_conn()
        c = conn.cursor()
        c.execute("SELECT id FROM campaigns WHERE status = 'draft'")
        draft_ids = [row["id"] for row in c.fetchall()]
        conn.close()
        for cid in draft_ids:
            send_campaign_for_approval(cid)
        print(f"  {len(draft_ids)} campaign(s) sent to Slack for approval.")

    print("\nDone. Check Slack to approve or change campaigns.")


def main():
    db.init_db()

    parser = argparse.ArgumentParser(
        description="Outbound Lead Engine — manual control",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("scrape", help="Pull leads from Google Maps")
    sub.add_parser("filter", help="AI-score raw leads for ICP fit")
    sub.add_parser("write", help="Write campaigns and send to Slack")

    notify_p = sub.add_parser("notify", help="Re-send a campaign to Slack")
    notify_p.add_argument("--id", type=int, metavar="CAMPAIGN_ID", required=True)

    sub.add_parser("run-all", help="Run steps 1 → 2 → 3 automatically")

    args = parser.parse_args()
    {
        "scrape": cmd_scrape,
        "filter": cmd_filter,
        "write": cmd_write,
        "notify": cmd_notify,
        "run-all": cmd_run_all,
    }[args.cmd](args)


if __name__ == "__main__":
    main()

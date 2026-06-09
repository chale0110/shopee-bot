#!/usr/bin/env python3
"""Shopee Bot — Duoke reply + Ad recharge + Flash Sale + BigSeller ship."""
import sys, os, time, threading, signal, yaml
from loguru import logger

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE_DIR)
sys.path.insert(0, BASE_DIR)

from src.browser.zhanfu import ZhanfuBrowser
from src.notifier.telegram import Notifier
from src.duoke_reply.duoke import DuokeReply
from src.ad_recharge.recharge import AdRecharge
from src.flash_sale.flash import FlashSaleManager
from src.bigseller_ship.ship import BigSellerShip
from src.scheduler.jobs import setup_scheduler


def load_config():
    for p in ["config.yaml", os.path.join("..", "config.yaml")]:
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                return yaml.safe_load(f)
    return {}


def setup_logging():
    os.makedirs("logs", exist_ok=True)
    logger.remove()
    logger.add(sys.stderr, format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>", level="INFO")
    logger.add("logs/bot_{time:YYYY-MM-DD}.log", rotation="10 MB", retention="30 days", level="DEBUG")


def main():
    setup_logging()
    logger.info("=" * 50)
    logger.info("Shopee Bot Starting...")
    logger.info("=" * 50)

    cfg = load_config()
    browser = ZhanfuBrowser(cfg)
    notifier = Notifier(cfg)
    notifier.send_sync("Shopee Bot started")

    duoke = DuokeReply(browser, notifier, cfg)
    ad = AdRecharge(browser, notifier, cfg)
    flash = FlashSaleManager(browser, notifier, cfg)
    bigseller = BigSellerShip(browser, notifier, cfg)

    sched = setup_scheduler(ad.execute, lambda: flash.run(), cfg)
    sched.start()
    logger.info("Scheduler started")

    for mod, name in [(duoke, "Duoke"), (bigseller, "BigSeller")]:
        t = threading.Thread(target=mod.run_loop, daemon=True, name=name)
        t.start()
        logger.info(f"{name} thread started")

    def shutdown(sig=None, frame=None):
        logger.info("Shutting down...")
        sched.shutdown(wait=False)
        notifier.send_sync("Shopee Bot stopped")
        sys.exit(0)

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    logger.info("All running. Ctrl+C to stop.")
    try:
        while True: time.sleep(60)
    except KeyboardInterrupt: shutdown()


if __name__ == "__main__":
    main()

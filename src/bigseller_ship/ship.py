"""BigSeller — Refresh → Orders → Awaiting Shipment → Check order → Arrange Order → Confirm"""
import time, random
from typing import List
from loguru import logger
import pyautogui
from src.browser.zhanfu import ZhanfuBrowser
from src.anti_detect.humanize import human_click, random_pause
from src.notifier.telegram import Notifier
from src.coords import get_coord

class BigSellerShip:
    def __init__(self, browser, notifier, config):
        self.browser = browser; self.notifier = notifier
        self.config = config.get("bigseller", {})
        self.poll_min = self.config.get("poll_interval_min", 10)
        self.poll_max = self.config.get("poll_interval_max", 20)

    def _c(self, label, fallback=(0,0)):
        return get_coord(label, fallback)

    def process_cycle(self):
        shipped = 0
        try:
            if not self.browser.ensure_focused("BigSeller"): return 0
            pyautogui.hotkey("ctrl","r"); time.sleep(random.uniform(3,6))
            if get_coord("bs_orders_tab"):
                human_click(*self._c("bs_orders_tab")); time.sleep(random.uniform(1,2))
            if get_coord("bs_awaiting_ship_tab"):
                human_click(*self._c("bs_awaiting_ship_tab")); time.sleep(random.uniform(1,3))
            chk = get_coord("bs_chk_order_1")
            if chk: human_click(*chk); time.sleep(random.uniform(0.2,0.5))
            for i in range(2,6):
                c = get_coord(f"bs_chk_order_{i}")
                if c: human_click(*c); time.sleep(random.uniform(0.1,0.3))
            random_pause(0.05,1,2)
            arr = get_coord("bs_btn_arrange")
            if arr:
                human_click(*arr); time.sleep(random.uniform(1,2))
                cfm = get_coord("bs_btn_confirm_arrange")
                if cfm: human_click(*cfm); time.sleep(random.uniform(1,2))
                shipped += 1
                self.notifier.send_sync(f"Orders arranged: {shipped}")
        except Exception as e:
            logger.error(f"BigSeller: {e}")
        return shipped

    def run_loop(self):
        logger.info("BigSeller started")
        while True:
            try:
                self.process_cycle()
                time.sleep(random.randint(self.poll_min, self.poll_max))
            except KeyboardInterrupt: break
            except Exception as e: logger.error(f"BigSeller: {e}"); time.sleep(60)

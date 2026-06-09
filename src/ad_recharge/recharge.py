"""Shopee ad recharge — Amount → Check Out → Confirm → Pay → PIN → Confirm → Shopee Ad"""
import time, random
from datetime import datetime
from loguru import logger
import pyautogui
from src.browser.zhanfu import ZhanfuBrowser
from src.anti_detect.humanize import human_click, human_type, random_pause
from src.notifier.telegram import Notifier
from src.coords import get_coord

class AdRecharge:
    def __init__(self, browser, notifier, config):
        self.browser = browser
        self.notifier = notifier
        self.config = config.get("ad_recharge", {})
        self.budget = self.config.get("budget_amount", 50000)
        self.pin = self.config.get("ad_pin", "050125")

    def _c(self, label, fallback=(0, 0)):
        return get_coord(label, fallback)

    def execute(self):
        logger.info("Ad recharge start")
        for c in ["ad_nav_ad_center","ad_btn_topup","ad_input_amount","ad_btn_checkout","ad_btn_confirm","ad_btn_pay","ad_input_pin","ad_btn_confirm_pay","ad_btn_shopee_ad"]:
            if get_coord(c) is None: logger.error(f"Missing: {c}"); return False
        try:
            if not self.browser.ensure_focused("Shopee"): return False
            random_pause(0.05, 1, 3)
            human_click(*self._c("ad_nav_ad_center")); time.sleep(random.uniform(2,4))
            human_click(*self._c("ad_btn_topup")); time.sleep(random.uniform(1,3))
            human_click(*self._c("ad_input_amount")); time.sleep(0.3)
            pyautogui.hotkey("ctrl","a"); time.sleep(0.1); pyautogui.press("delete"); time.sleep(0.2)
            human_type(str(self.budget)); time.sleep(random.uniform(0.5,1))
            human_click(*self._c("ad_btn_checkout")); time.sleep(random.uniform(2,4))
            human_click(*self._c("ad_btn_confirm")); time.sleep(random.uniform(2,3))
            human_click(*self._c("ad_btn_pay")); time.sleep(random.uniform(1,2))
            human_click(*self._c("ad_input_pin")); time.sleep(0.3); human_type(self.pin); time.sleep(random.uniform(0.5,1))
            human_click(*self._c("ad_btn_confirm_pay")); time.sleep(random.uniform(2,4))
            human_click(*self._c("ad_btn_shopee_ad")); time.sleep(random.uniform(1,2))
            msg = f"Ad done: Rp {self.budget} at {datetime.now().strftime('%H:%M')}"
            logger.info(msg); self.notifier.send_sync(msg); return True
        except Exception as e:
            logger.error(f"Ad failed: {e}"); self.notifier.notify_error_sync("AdRecharge", str(e)); return False

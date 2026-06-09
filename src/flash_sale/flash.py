"""Shopee Flash Sale — Duplicate → Select Slot → Check → Confirm → Stock → Update All → Select All → Enable → Confirm"""
import time, random
from loguru import logger
from src.browser.zhanfu import ZhanfuBrowser
from src.anti_detect.humanize import human_click, human_type, human_scroll, random_pause
from src.notifier.telegram import Notifier
from src.coords import get_coord

class FlashSaleManager:
    def __init__(self, browser, notifier, config):
        self.browser = browser; self.notifier = notifier
        self.config = config.get("flash_sale", {})
        self.stock = self.config.get("campaign_stock", 5)
        self.slots = self.config.get("slot_count", 3)
        self.offset = self.config.get("slot_offset_y", 45)

    def _c(self, label, fallback=(0,0)):
        return get_coord(label, fallback)

    def run(self, name=""):
        logger.info(f"Flash sale: {name or 'default'}, {self.slots} slots")
        base = get_coord("fs_chk_slot_1")
        if not base: logger.error("Missing fs_chk_slot_1"); return False
        if not self.browser.ensure_focused("Shopee"): return False
        human_click(*self._c("fs_tab_flash_sale")); time.sleep(random.uniform(2,4))
        ok = 0
        for i in range(self.slots):
            pos = (base[0], base[1] + i * self.offset)
            try:
                self._one(pos); ok += 1
                time.sleep(random.uniform(4,8))
            except Exception as e:
                logger.error(f"Slot {i+1}: {e}")
        msg = f"Flash sale: {ok}/{self.slots} done"; logger.info(msg); self.notifier.send_sync(msg)
        return ok > 0

    def _one(self, pos):
        human_click(*self._c("fs_tab_flash_sale")); time.sleep(random.uniform(1,2))
        human_scroll(3,"down"); time.sleep(0.5)
        human_click(*self._c("fs_btn_duplicate")); time.sleep(random.uniform(2,3))
        human_click(*self._c("fs_btn_select_time")); time.sleep(random.uniform(0.5,1))
        human_click(*pos); time.sleep(random.uniform(0.3,0.5))
        human_click(*self._c("fs_btn_confirm_slot")); time.sleep(random.uniform(1,2))
        human_click(*self._c("fs_input_campaign_stock")); time.sleep(0.2)
        human_type(str(self.stock)); time.sleep(random.uniform(0.3,0.6))
        human_click(*self._c("fs_btn_update_all")); time.sleep(random.uniform(0.5,1))
        human_click(*self._c("fs_chk_select_all")); time.sleep(0.3)
        human_click(*self._c("fs_btn_enable")); time.sleep(random.uniform(1,2))
        human_click(*self._c("fs_btn_confirm")); time.sleep(random.uniform(2,4))
        logger.info(f"Slot at {pos} done")

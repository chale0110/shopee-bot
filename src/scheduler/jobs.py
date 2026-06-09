from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from loguru import logger

def setup_scheduler(ad_func, flash_func, config):
    s = BackgroundScheduler(timezone="Asia/Shanghai")
    for t in config.get("ad_recharge", {}).get("schedules", ["07:30","14:00","17:00"]):
        h, m = t.split(":")
        s.add_job(ad_func, CronTrigger(hour=int(h), minute=int(m)), id=f"ad_{t}", replace_existing=True)
        logger.info(f"Ad recharge: {t}")
    s.add_job(lambda: logger.info("Health OK"), CronTrigger(minute=0), id="health")
    return s

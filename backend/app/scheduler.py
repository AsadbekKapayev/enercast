from apscheduler.schedulers.background import BackgroundScheduler
from app.services.training_scheduler import run_training_cycle


scheduler = BackgroundScheduler()


def start_scheduler():
    scheduler.add_job(
        run_training_cycle,
        "interval",
        minutes=1,
        id="training_job",
        replace_existing=True,
        max_instances=1,
    )

    scheduler.start()
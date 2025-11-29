"""
Scheduler
Artion Medical - Tender Intelligence System

Handles daily scheduling of scraping and reporting.
"""

import logging
from datetime import datetime
import time
from typing import Callable, List
import pytz

logger = logging.getLogger(__name__)


class DailyScheduler:
    """
    Scheduler for daily execution at specified times.
    
    Usage:
        scheduler = DailyScheduler(
            run_times=['07:00', '12:00', '16:00'],
            timezone='Europe/Athens'
        )
        scheduler.add_job(run_pipeline)
        scheduler.start()
    """
    
    def __init__(
        self,
        run_times: List[str],
        timezone: str = 'Europe/Athens'
    ):
        """
        Initialize scheduler.
        
        Args:
            run_times: List of times in HH:MM format
            timezone: IANA timezone string
        """
        self.run_times = run_times  # e.g., ['07:00', '12:00', '16:00']
        self.timezone = pytz.timezone(timezone)
        self.jobs = []
        self.running = False
    
    def add_job(self, func: Callable, *args, **kwargs):
        """
        Add job to run at scheduled times.
        
        Args:
            func: Function to execute
            args: Positional arguments
            kwargs: Keyword arguments
        """
        self.jobs.append({
            'func': func,
            'args': args,
            'kwargs': kwargs
        })
        logger.info(f"Added job: {func.__name__}")
    
    def start(self):
        """Start scheduler (blocking)."""
        self.running = True
        logger.info(f"Scheduler started. Run times: {self.run_times}")
        
        try:
            while self.running:
                now = datetime.now(self.timezone)
                current_time_str = now.strftime('%H:%M')
                
                if current_time_str in self.run_times:
                    logger.info(f"Execution time reached: {current_time_str}")
                    self._run_all_jobs()
                    
                    # Wait 61 seconds to avoid duplicate runs
                    time.sleep(61)
                else:
                    # Check every 30 seconds
                    time.sleep(30)
        
        except KeyboardInterrupt:
            logger.info("Scheduler stopped by user")
            self.stop()
        except Exception as e:
            logger.error(f"Scheduler error: {e}")
            raise
    
    def stop(self):
        """Stop scheduler."""
        self.running = False
        logger.info("Scheduler stopped")
    
    def _run_all_jobs(self):
        """Execute all scheduled jobs."""
        for i, job in enumerate(self.jobs):
            try:
                logger.info(f"Running job {i+1}/{len(self.jobs)}: {job['func'].__name__}")
                job['func'](*job['args'], **job['kwargs'])
                logger.info(f"Job {i+1} completed successfully")
            except Exception as e:
                logger.error(f"Job {i+1} failed: {e}")
                # Continue with next job even if one fails
                continue


class APSchedulerWrapper:
    """
    Wrapper for APScheduler for more advanced scheduling.
    
    Usage:
        scheduler = APSchedulerWrapper()
        scheduler.add_daily_job(run_pipeline, times=['07:00', '12:00', '16:00'])
        scheduler.start()
    """
    
    def __init__(self, timezone: str = 'Europe/Athens'):
        """Initialize APScheduler wrapper."""
        try:
            from apscheduler.schedulers.background import BackgroundScheduler
            self.BackgroundScheduler = BackgroundScheduler
            self.scheduler = BackgroundScheduler(timezone=timezone)
            self.available = True
        except ImportError:
            logger.warning("APScheduler not installed, using simple scheduler")
            self.available = False
    
    def add_daily_job(self, func: Callable, times: List[str]):
        """
        Add daily job at specified times.
        
        Args:
            func: Function to execute
            times: List of times in HH:MM format
        """
        if not self.available:
            logger.warning("APScheduler not available")
            return
        
        for time_str in times:
            hour, minute = map(int, time_str.split(':'))
            self.scheduler.add_job(
                func,
                'cron',
                hour=hour,
                minute=minute,
                id=f"{func.__name__}_{time_str}"
            )
            logger.info(f"Added daily job {func.__name__} at {time_str}")
    
    def start(self):
        """Start scheduler."""
        if self.available:
            self.scheduler.start()
            logger.info("APScheduler started")
    
    def stop(self):
        """Stop scheduler."""
        if self.available:
            self.scheduler.shutdown()
            logger.info("APScheduler stopped")

import logging
import sys

class JobCorrelationFilter(logging.Filter):
    """Injects a job_id into the log record if available, else 'system'."""
    def __init__(self):
        super().__init__()
        self.current_job_id = "system"

    def filter(self, record):
        record.job_id = self.current_job_id
        return True

def setup_logger(name: str = "cyberflow") -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        
        # Standard text format with [job_id] prefix for GitHub Actions readability
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | [%(job_id)s] | %(name)s:%(lineno)d | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        handler.setFormatter(formatter)
        
        correlation_filter = JobCorrelationFilter()
        handler.addFilter(correlation_filter)
        logger.addFilter(correlation_filter)
        logger.addHandler(handler)
        
    return logger

def set_current_job_id(job_id: str):
    """Update the correlation ID for all loggers."""
    for logger in [logging.getLogger(name) for name in logging.root.manager.loggerDict]:
        for f in logger.filters:
            if isinstance(f, JobCorrelationFilter):
                f.current_job_id = job_id

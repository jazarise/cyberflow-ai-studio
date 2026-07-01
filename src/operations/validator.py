from .models import BackupRecord

class OperationsValidator:
    @staticmethod
    def is_backup_valid(record: BackupRecord) -> bool:
        import os
        return os.path.exists(record.path) and record.size_bytes > 0

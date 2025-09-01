from abc import ABC, abstractmethod

class BaseTracker(ABC):
    def __init__(self, sheet_df, backend_df):
        """
        sheet_df: DataFrame of exceptions for this partner
        backend_df: DataFrame from mini/ export
        """
        self.sheet_df = sheet_df.copy()
        self.backend_df = backend_df.copy()

    @abstractmethod
    def apply_tracking_logic(self):
        """
        Return sheet_df with new columns/status updates.
        """
        pass

from abc import ABC, abstractmethod

class BaseStorageAdapter(ABC):
    """Abstract base class for cloud storage adapters."""

    @abstractmethod
    def upload_file(self, local_filepath: str, destination_blob_name: str, config: dict) -> str:
        """Uploads a local file to the configured cloud storage.

        Args:
            local_filepath: The path to the local file to upload.
            destination_blob_name: The desired name/path for the file in cloud storage.
            config: Dictionary containing specific configuration for this adapter
                    (e.g., bucket name, credentials/API keys).

        Returns:
            A public URL or identifier for the uploaded file, if applicable,
            otherwise an empty string or None.
        """
        pass 
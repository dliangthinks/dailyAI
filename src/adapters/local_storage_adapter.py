import os
import shutil
import logging
from .base_storage_adapter import BaseStorageAdapter

class LocalStorageAdapter(BaseStorageAdapter):
    """Adapter for storing files locally on the filesystem."""

    def upload_file(self, local_filepath: str, destination_blob_name: str, config: dict) -> str:
        """Handles file storage locally. 

        For local storage, 'uploading' might mean ensuring the file is in the 
        correct output directory. Since the TTS adapter likely already saved it 
        there, this adapter can simply confirm its existence and return the path.
        It could also be implemented to copy the file if it was generated elsewhere.

        Args:
            local_filepath: The path to the local file that was generated (e.g., the MP3).
            destination_blob_name: The desired final name/path (relative to output dir),
                                   often the same as the filename part of local_filepath.
            config: The application configuration dictionary (used to find output path).

        Returns:
            The local filepath where the file is stored, confirming it's "uploaded".
            Returns an empty string if the source file doesn't exist.
        """
        output_dir = config.get('paths', {}).get('output_dir', 'output')
        # Ensure the destination blob name is just the filename if local_filepath contains a path
        final_filename = os.path.basename(destination_blob_name)
        destination_path = os.path.join(output_dir, final_filename)

        try:
            if not os.path.exists(local_filepath):
                logging.error(f"Local source file not found: {local_filepath}")
                return ""

            # Ensure the output directory exists
            os.makedirs(output_dir, exist_ok=True)

            # If the source path is different from the final destination path,
            # copy the file. Otherwise, it's already in place.
            if os.path.abspath(local_filepath) != os.path.abspath(destination_path):
                logging.info(f"Copying file from {local_filepath} to {destination_path}")
                shutil.copy2(local_filepath, destination_path) # copy2 preserves metadata
            else:
                logging.info(f"File {local_filepath} is already in the destination directory.")

            logging.info(f"File 'uploaded' locally to: {destination_path}")
            return destination_path # Return the final path

        except Exception as e:
            logging.error(f"Error during local file storage ({local_filepath} -> {destination_path}): {e}", exc_info=True)
            return "" 
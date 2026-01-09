"""
Module for file handling utilities.

This module provides utility functions for:
- Safely deleting files and folders.
- Encoding files.
- Getting file information (metadata).
- Validating file paths and extensions.

Functions:
- get_file_size_in_mb: Calculate the file size in megabytes based on the file at the specified path.
- safe_remove_file: Ensure the file is deleted if it exists.
- safe_remove_directory: Ensure the directory is deleted if it exists.
- encode_file_to_base64: Encodes the contents of a file to Base64 and returns the encoded string.
- rglob_excluding: Recursively glob for files matching the pattern, excluding specific conditions and (optionally) including directories.
- get_usda_file_path: Given a list of file paths, this function finds and returns the path of the first file with a '.usda' extension and the same name as its parent directory.
"""

import base64
import logging
import shutil
from pathlib import Path
from typing import Callable, List, Optional, Set, Union

from si_python_utils.errors.file_errors import FileHandlingError
from si_python_utils.model_schemas.common import Base64StringContent
from si_python_utils.model_schemas.files import FileDetails, FileUpload

from .logging_utils import LogLevel

# pylint: disable=logging-fstring-interpolation


def safe_remove_file(file_path: Union[str, Path], logger: logging.Logger) -> None:
    """
    Ensure the file is deleted if it exists.

    Args:
        file_path (str or Path): The path to the file.
        logger (logging.Logger): The logger to use.

    Raises:
        FileHandlingError: If the file cannot be deleted.
    """
    if isinstance(file_path, str):
        file_path: Path = Path(file_path)

    if file_path.is_dir():
        logger.warning(
            f"Attempted to safely remove file, but received a directory path. Attempting to safely remove directory instead: ({file_path=})"
        )
        safe_remove_directory(directory_path=file_path, logger=logger)

    try:
        logger.debug(f"Deleting file if it exists: {file_path}")
        file_path.unlink()
        logger.debug(f"Deleted existing file: {file_path}")

    except FileNotFoundError:
        logger.debug(f"File does not exist, deletion skipped: {file_path}")
    except PermissionError as e:
        logger.exception(
            f"Error safely removing file (permission denied): {file_path.resolve()}"
        )
        raise FileHandlingError(
            file_path=file_path,
            details=f"Error safely removing file (permission denied): {file_path.resolve()}",
        ) from e


def safe_remove_directory(
    directory_path: Union[str, Path],
    logger: logging.Logger,
    log_level: LogLevel = LogLevel.INFO,
) -> None:
    """
    Ensure the directory is deleted if it exists.

    Args:
        directory_path (str or Path): The path to the directory.
        logger (logging.Logger): The logger to use.
        log_level (LogLevel], optional): The log level for logging messages. Defaults to LogLevel.INFO.

    Raises:
        FileHandlingError: If the directory cannot be deleted.
    """
    if isinstance(directory_path, str):
        directory_path: Path = Path(directory_path)

    try:
        if directory_path.exists() and directory_path.is_dir():
            logger.log(
                level=log_level,
                msg=f"Removing directory at '{directory_path.resolve()}'",
            )
            shutil.rmtree(directory_path)
            logger.log(
                level=log_level,
                msg=f"Successfully removed directory at '{directory_path.resolve()}'",
            )
        else:
            logger.log(
                level=log_level,
                msg=f"Directory not found: '{directory_path.resolve()}'",
            )

    except FileNotFoundError as e:
        logger.error(
            f"Error safely removing directory (directory not found: {directory_path.resolve()}): {e}"
        )
        raise FileHandlingError(
            file_path=directory_path,
            details=f"Error safely removing directory (directory not found: {directory_path.resolve()}): {e}",
        ) from e
    except PermissionError as e:
        logger.error(
            f"Error safely removing directory (permission denied: {directory_path.resolve()}): {e}"
        )
        raise FileHandlingError(
            file_path=directory_path,
            details=f"Error safely removing directory (permission denied: {directory_path.resolve()}): {e}",
        ) from e
    except NotADirectoryError as e:
        logger.error(
            f"Error safely removing directory (path is not a directory: {directory_path.resolve()}): {e}"
        )
        raise FileHandlingError(
            file_path=directory_path,
            details=f"Error safely removing directory (path is not a directory: {directory_path.resolve()}): {e}",
        ) from e
    except OSError as e:
        logger.error(
            f"Error safely removing directory (error removing directory: {directory_path.resolve()}): {e}"
        )
        raise FileHandlingError(
            file_path=directory_path,
            details=f"Error safely removing directory (error removing directory: {directory_path.resolve()}): {e}",
        ) from e


def encode_file_to_base64(file_path: Path) -> str:
    """
    Encodes the contents of a file to Base64 and returns the encoded string.

    Args:
        file_path (Path): The path to the file to be encoded.

    Returns:
        str: The Base64 encoded string of the file's contents.

    Raises:
        FileNotFoundError: If the file does not exist.
        IsADirectoryError: If the file is a directory.
        PermissionError: If the file cannot be read.
    """
    if not isinstance(file_path, Path):
        file_path: Path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if file_path.is_dir():
        raise IsADirectoryError(f"File is a directory: {file_path}")

    # Read file as bytes
    file_bytes: bytes = file_path.read_bytes()

    # Encode bytes to Base64
    encoded_bytes: bytes = base64.b64encode(file_bytes)

    # Convert the bytes to a string
    base64_string_file_content: str = encoded_bytes.decode("utf-8")

    return base64_string_file_content


def rglob_excluding(
    path: Path,
    pattern: str,
    exclude_condition_met: Callable[[Path], bool] = lambda x: False,
    include_directories: bool = False,
    ignored_ancestors: str = "",
) -> List[Path]:
    """
    Recursively glob for files matching the pattern, excluding specific conditions and (optionally) including directories.
    Removes specified ancestors from the paths produced.

    Args:
        path (Path): The directory to search.
        pattern (str): The glob pattern to match.
        exclude_condition_met (Callable[[Path], bool]): A callable that returns True if the path should be excluded based on custom criteria.
        include_directories (bool): Whether to include directories in the results.
        ignored_ancestors (str): Ancestor part of the path to be removed from the results.

    Returns:
        List[Path]: A list of Paths that match the pattern but do not have the excluded extensions and meet the exclusion criteria.

    Raises:
        ValueError: If the path is not a directory, if the path does not exist or if the ancestor path is not an ancestor of the path.
    """
    if not path.is_dir():
        raise ValueError(f"Path is not a directory: {path}")

    if not path.exists():
        raise ValueError(f"Path does not exist: {path}")

    result: List[Path] = [
        _path
        for _path in path.rglob(pattern)
        if (
            not exclude_condition_met(_path)  # Filter based on custom criteria
            and (  # Paths must be files unless optional include directories flag is set
                _path.is_file() or include_directories
            )
        )
    ]

    if ignored_ancestors:
        # Remove specified ancestors from the paths produced
        ancestor_path: Path = Path(ignored_ancestors).resolve()

        if not ancestor_path in path.resolve().parents:
            raise ValueError(
                f"Ancestor path not an ancestor of path: {ancestor_path=}, {path=}"
            )

        if ancestor_path in path.resolve().parents:
            result = [
                _path.resolve().relative_to(ancestor_path)  # Remove specified ancestors
                for _path in result
            ]

    return result


def get_usda_file_path(asset_files: List[Path]) -> Path:
    """
    Given a list of file paths, this function finds and returns the path of the first file with a '.usda'
    extension and the same name as its parent directory. If no such file is found, a `FileNotFoundError`
    is raised.

    Args:
        asset_files (List[Path]): A list of file paths.

    Returns:
        Path: The path of the first file with a '.usda' extension and the same name as its parent
        directory.

    Raises:
        FileNotFoundError: If no file with the specified conditions is found.

    Example:
        >>> get_usda_file_path([Path('path/to/file.usda'), Path('path/to/file.txt')])
        Path('path/to/file.usda')
    """
    try:
        return [
            asset_path
            for asset_path in asset_files
            if asset_path.suffix == ".usda"
            and asset_path.stem == asset_path.parent.stem
        ].pop()
    except IndexError as e:
        raise FileNotFoundError("No matching USDA file found.") from e


def get_file_size_in_mb(file_path: Union[str, Path], decimal_places: int = 2) -> float:
    """
    Calculate the file size in megabytes based on the file at the specified path.

    Args:
        file_path (str or Path): The path to the file to get the size of.
        decimal_places (int, optional): The number of decimal places to round the result to. Defaults to 2.

    Returns:
        float: The file size in megabytes rounded to the specified number of decimal places.
    """
    if isinstance(file_path, str):
        file_path: Path = Path(file_path)

    file_size_bytes: int = file_path.stat().st_size
    file_size_mb: float = file_size_bytes / (1024 * 1024)

    return round(file_size_mb, decimal_places)


def get_all_files_in_directory(
    directory_path: Union[str, Path],
    file_types: Optional[List[str]] = None,
    sort_files: bool = False,
) -> List[Path]:
    """
    Get all files in a directory, optionally filtering by file types and sorting.

    Args:
        directory_path (Union[str, Path]): The path to the directory.
        file_types (Optional[List[str]], optional): A list of file extensions to filter by (e.g., ["txt", "pdf"]). Defaults to None.
        sort_files (bool, optional): Whether to sort the files. Defaults to False.

    Returns:
        List[Path]: The list of files in the directory.

    Raises:
        FileNotFoundError: If the directory does not exist.
        NotADirectoryError: If the provided path is not a directory.
    """
    # Ensure directory_path is a Path object
    if isinstance(directory_path, str):
        directory_path = Path(directory_path)

    # Check if the path exists
    if not directory_path.exists():
        raise FileNotFoundError(f"The directory {directory_path} does not exist.")

    # Check if the path is a directory
    if not directory_path.is_dir():
        raise NotADirectoryError(f"The path {directory_path} is not a directory.")

    # Collect all files in the directory
    files: List[Path] = list(directory_path.glob("*"))

    if file_types is not None:
        file_types: List[str] = [
            file_type.lstrip(".").lower().strip() for file_type in file_types
        ]  # Normalize file_types to lowercase

        files: List[Path] = [
            file for file in files if file.suffix.lstrip(".").lower() in file_types
        ]

    # Sort the files if the sort_files flag is True
    if sort_files:
        files: List[Path] = sorted(files)

    return files


def combine_paths_on_common_folder(
    base_path: Path, other_path: Path, allow_no_common_folder: bool = False
) -> Path:
    if not isinstance(base_path, Path):
        base_path: Path = Path(base_path)

    if not isinstance(other_path, Path):
        other_path: Path = Path(other_path)

    # Convert paths to lists of parts (directories)
    base_parts = base_path.parts
    other_parts = other_path.parts

    # Find the index where the common folder starts
    common_idx = None
    for i in range(len(base_parts)):
        if base_parts[i:] == other_parts[: len(base_parts) - i]:
            common_idx = i
            break

    # If no common part is found, return None or raise an exception
    if common_idx is None:
        if not allow_no_common_folder:
            raise ValueError("No common folder found to combine the paths.")
        else:
            return base_path / other_path

    # Combine the base and other paths starting from the common folder
    combined_path = Path(*base_parts[:common_idx]) / Path(*other_parts)

    return combined_path


def read_files_from_folder(
    folder_path: Path,
    file_format: str,
    acceptable_file_extensions: Set[str],
) -> List[FileUpload]:
    if not folder_path.exists() or not folder_path.is_dir():
        raise FileNotFoundError(f"Asset renders folder not found: {folder_path}")

    acceptable_file_extensions: Set[str] = {
        extension.lower().lstrip(".") for extension in acceptable_file_extensions
    }

    file_uploads: List[FileUpload] = []
    file_path: Path
    for file_path in folder_path.iterdir():
        if file_path.is_file() and (
            file_path.suffix.lower().lstrip(".") == file_format
            or (file_path.suffix.lower().lstrip(".") in acceptable_file_extensions)
        ):
            file_details: FileDetails = FileDetails(
                file_stem=file_path.stem, mime_type=file_path.suffix
            )
            file_content: Base64StringContent = Base64StringContent(
                base64_string_content=encode_file_to_base64(file_path=file_path)
            )

            file_upload = FileUpload(
                file_details=file_details, file_content=file_content
            )

            file_uploads.append(file_upload)

    return file_uploads

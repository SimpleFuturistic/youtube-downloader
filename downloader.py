from pathlib import Path
from typing import Callable, Optional

import yt_dlp

class DownloaderError(Exception):
    """Raised when a YouTube download operation fails."""

class YouTubeDownloader:

    AUDIO_QUALITIES = ["320", "256", "192", "128", "best"]

    def __init__(self, download_dir: Optional[str | Path] = None):
        if download_dir is not None and str(download_dir).strip():
            self.download_dir = Path(download_dir).expanduser()
        else:
            self.download_dir = Path.home() / "Downloads"

        self.download_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _base_options() -> dict:
        return {
            "quiet": True,
            "no_warnings": True,
            "ignoreerrors": False,
        }

    def fetch_info(self, url: str) -> dict:
        """Fetch video or playlist metadata."""

        try:
            with yt_dlp.YoutubeDL(self._base_options()) as ydl:
                info = ydl.extract_info(url, download=False)

            if not info:
                raise DownloaderError(
                    "Could not retrieve information from this URL."
                )

            return info

        except DownloaderError:
            raise

        except Exception as exc:
            raise DownloaderError(
                f"Failed to fetch YouTube information: {exc}"
            ) from exc

    @staticmethod
    def is_playlist(info: dict) -> bool:
        """Determine whether the metadata represents a playlist."""

        return (
            info.get("_type") in ("playlist", "multi_video")
            or "entries" in info
        )

    @staticmethod
    def get_video_formats(info: dict) -> list[int]:
        """Return available MP4 video resolutions."""

        heights = set()

        for fmt in info.get("formats", []):
            if (
                fmt.get("vcodec") not in (None, "none")
                and fmt.get("height")
            ):
                heights.add(int(fmt["height"]))

        return sorted(heights, reverse=True)

    @staticmethod
    def get_audio_formats(info: dict) -> list[dict]:
        """Return available audio-only formats."""

        formats = []

        for fmt in info.get("formats", []):
            if fmt.get("vcodec") != "none":
                continue

            if fmt.get("acodec") in (None, "none"):
                continue

            bitrate = fmt.get("abr") or fmt.get("tbr") or 0

            formats.append({
                "format_id": fmt["format_id"],
                "abr": float(bitrate),
                "ext": fmt.get("ext", "unknown"),
                "label": (
                    f"{int(bitrate)} kbps ({fmt.get('ext', 'unknown')})"
                    if bitrate
                    else f"Unknown bitrate ({fmt.get('ext', 'unknown')})"
                ),
            })

        # Remove duplicate format IDs.
        unique_formats = {
            item["format_id"]: item
            for item in formats
        }

        return sorted(
            unique_formats.values(),
            key=lambda item: item["abr"],
            reverse=True,
        )

    @staticmethod
    def get_entry_url(entry: dict) -> Optional[str]:
        """Resolve a playlist entry into a usable URL."""

        for key in ("webpage_url", "original_url"):
            value = entry.get(key)

            if value and value.startswith(("http://", "https://")):
                return value

        video_id = entry.get("id")

        if video_id:
            return f"https://www.youtube.com/watch?v={video_id}"

        value = entry.get("url")

        if value:
            if value.startswith(("http://", "https://")):
                return value

            return f"https://www.youtube.com/watch?v={value}"

        return None

    def get_common_resolutions(
        self,
        playlist_info: dict,
        sample_size: int = 3,
    ) -> list[int]:
        """
        Find resolutions available across sampled playlist entries.

        This is an estimate based on the first few inspectable entries.
        """

        entries = playlist_info.get("entries") or []

        if not entries:
            return []

        common_heights = None
        checked = 0

        for entry in entries:
            if checked >= sample_size:
                break

            if not entry:
                continue

            entry_url = self.get_entry_url(entry)

            if not entry_url:
                continue

            try:
                info = self.fetch_info(entry_url)
                heights = set(self.get_video_formats(info))

                if not heights:
                    continue

                if common_heights is None:
                    common_heights = heights
                else:
                    common_heights.intersection_update(heights)

                checked += 1

            except Exception:
                continue

        if not common_heights:
            return []

        return sorted(common_heights, reverse=True)

    @staticmethod
    def _sanitize_folder_name(name: str) -> str:
        """Sanitize a playlist name for use as a folder name."""

        sanitized = yt_dlp.utils.sanitize_filename(
            name,
            restricted=False,
        )

        sanitized = sanitized.strip(" .")

        return sanitized or "YouTube Playlist"

    def get_output_directory(self, info: dict) -> Path:
        """
        Individual video/audio:
            destination/

        Playlist:
            destination/Playlist Name/
        """

        if not self.is_playlist(info):
            return self.download_dir

        playlist_name = info.get("title") or "YouTube Playlist"

        playlist_folder = (
            self.download_dir
            / self._sanitize_folder_name(playlist_name)
        )

        playlist_folder.mkdir(parents=True, exist_ok=True)

        return playlist_folder

    def download(
        self,
        url: str,
        info: dict,
        mode: str,
        quality,
        progress_callback: Optional[Callable[[dict], None]] = None,
    ) -> Path:
        """Download a YouTube video or playlist."""

        # Normalize the mode defensively.
        mode = str(mode).strip().lower()

        if mode not in ("video", "audio"):
            raise DownloaderError(
                f"Unsupported download mode: {mode!r}. "
                "Expected 'video' or 'audio'."
            )

        is_playlist = self.is_playlist(info)
        output_directory = self.get_output_directory(info)

        output_template = str(
            output_directory / "%(title).200B [%(id)s].%(ext)s"
        )

        options = {
            "quiet": True,
            "no_warnings": True,
            "ignoreerrors": False,
            "outtmpl": output_template,
            "noplaylist": not is_playlist,
            "progress_hooks": (
                [progress_callback]
                if progress_callback
                else []
            ),
        }

        # --------------------------------------------------
        # VIDEO
        # --------------------------------------------------

        if mode == "video":

            try:
                height = int(quality)
            except (TypeError, ValueError) as exc:
                raise DownloaderError(
                    "Please select a valid video resolution."
                ) from exc

            options["format"] = (
                f"bestvideo[height<={height}][ext=mp4]+bestaudio/"
                f"bestvideo[height<={height}]+bestaudio/"
                f"best[height<={height}]/best"
            )

            options["merge_output_format"] = "mp4"

        # --------------------------------------------------
        # AUDIO
        # --------------------------------------------------

        elif mode == "audio":

            if not is_playlist and isinstance(quality, dict):
                format_id = quality.get("format_id")

                if format_id:
                    options["format"] = format_id
                else:
                    options["format"] = "bestaudio/best"

                # A single video uses its selected source format.
                # Convert that source to MP3 at a high-quality bitrate.
                selected_bitrate = "192"

            else:
                options["format"] = "bestaudio/best"

                selected_bitrate = str(quality).lower()

            if selected_bitrate == "best":
                selected_bitrate = "320"

            if selected_bitrate not in self.AUDIO_QUALITIES:
                selected_bitrate = "192"

            options["postprocessors"] = [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": selected_bitrate,
                }
            ]

        # --------------------------------------------------
        # DOWNLOAD
        # --------------------------------------------------

        try:
            with yt_dlp.YoutubeDL(options) as ydl:
                ydl.download([url])

            return output_directory

        except Exception as exc:
            raise DownloaderError(
                f"Download failed: {exc}"
            ) from exc

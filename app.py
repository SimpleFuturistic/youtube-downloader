from pathlib import Path
from urllib.parse import urlparse
import os
import sys
import subprocess
import tkinter as tk
from tkinter import filedialog

import streamlit as st

from downloader import YouTubeDownloader, DownloaderError

# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="YouTube Downloader",
    page_icon="🎬",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown(
    """
    <style>
        .main .block-container {
            max-width: 850px;
            padding-top: 2.5rem;
            padding-bottom: 3rem;
        }

        .hero {
            text-align: center;
            padding: 1.5rem 0 1rem 0;
        }

        .hero-icon {
            font-size: 3.5rem;
            margin-bottom: 0.2rem;
        }

        .hero-title {
            font-size: 2.2rem;
            font-weight: 800;
            letter-spacing: -1px;
            margin-bottom: 0.3rem;
        }

        .hero-subtitle {
            color: var(--text-color);
            opacity: 0.7;
            font-size: 1rem;
        }

        .section-heading {
            font-size: 1.15rem;
            font-weight: 700;
            margin-bottom: 0.8rem;
        }

        div[data-testid="stButton"] button {
            border-radius: 12px;
            min-height: 3rem;
            font-weight: 600;
            transition: all 0.15s ease-in-out;
        }

        div[data-testid="stTextInput"] input {
            border-radius: 10px;
        }

        div[data-testid="stProgress"] > div {
            border-radius: 20px;
        }

        .info-note {
            opacity: 0.7;
            font-size: 0.85rem;
        }

        .mode-caption {
            text-align: center;
            font-size: 0.85rem;
            opacity: 0.7;
            margin-top: -0.3rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==================================================
# SESSION STATE
# ==================================================

DEFAULT_STATE = {
    "url": "",
    "info": None,
    "download_mode": "video",
    "download_dir": "",
    "downloaded": False,
    "last_download_folder": None,
    "download_error": None,
    "playlist_resolutions": None,
}

for key, value in DEFAULT_STATE.items():
    if key not in st.session_state:
        st.session_state[key] = value

def reset_download():
    """Reset the application for another download."""

    st.session_state.url = ""
    st.session_state.info = None
    st.session_state.download_mode = "video"
    st.session_state.downloaded = False
    st.session_state.last_download_folder = None
    st.session_state.download_error = None
    st.session_state.playlist_resolutions = None

def select_video_mode():
    st.session_state.download_mode = "video"


def select_audio_mode():
    st.session_state.download_mode = "audio"

# ==================================================
# URL VALIDATION
# ==================================================

ALLOWED_DOMAINS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
    "youtu.be",
    "www.youtu.be",
}

def is_valid_youtube_url(url: str) -> bool:
    """Validate the YouTube URL domain."""

    try:
        parsed = urlparse(url.strip())

        return (
            parsed.scheme in ("http", "https")
            and parsed.hostname is not None
            and parsed.hostname.lower() in ALLOWED_DOMAINS
        )

    except Exception:
        return False

# ==================================================
# GENERAL HELPERS
# ==================================================

def format_duration(seconds):
    if seconds is None:
        return "Unknown"

    seconds = int(seconds)

    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)

    if hours:
        return f"{hours:02}:{minutes:02}:{seconds:02}"

    return f"{minutes:02}:{seconds:02}"

def get_destination_path() -> Path:
    """Use the custom path or the user's Downloads folder."""

    custom_path = st.session_state.download_dir.strip()

    if custom_path:
        return Path(custom_path).expanduser()

    return Path.home() / "Downloads"

def browse_download_directory():
    """Open the native Windows folder selection dialog."""

    root = None

    try:
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)

        selected_folder = filedialog.askdirectory(
            parent=root,
            title="Choose Download Destination",
            initialdir=str(get_destination_path()),
            mustexist=True,
        )

        if selected_folder:
            st.session_state.download_dir = selected_folder

    except Exception as exc:
        st.session_state.download_error = (
            f"Could not open the folder browser: {exc}"
        )

    finally:
        if root is not None:
            root.destroy()

def open_folder(path: Path):
    """Open a folder in the operating system's file manager."""

    try:
        if sys.platform == "win32":
            os.startfile(str(path))

        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(path)])

        else:
            subprocess.Popen(["xdg-open", str(path)])

    except Exception as exc:
        st.warning(f"Could not open folder: {exc}")

# ==================================================
# HERO
# ==================================================

st.markdown(
    """
    <div class="hero">
        <div class="hero-icon">🎬</div>
        <div class="hero-title">YouTube Downloader</div>
        <div class="hero-subtitle">
            Your videos and audio, ready to download.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.divider()

# ==================================================
# STEP 1: ENTER YOUTUBE URL
# ==================================================

st.markdown(
    '<div class="section-heading">🔗 1. Enter YouTube URL</div>',
    unsafe_allow_html=True,
)

url_verified = st.session_state.info is not None
url_entered = bool(st.session_state.url.strip())

st.text_input(
    "YouTube URL",
    key="url",
    placeholder="Paste a YouTube video or playlist URL here...",
    disabled=url_verified,
)

# Show Fetch button only when a URL has been entered
# and metadata has not yet been successfully retrieved.
if url_entered and not url_verified:

    if st.button(
        "🔍 Fetch Video Information",
        type="primary",
        use_container_width=True,
    ):

        url = st.session_state.url.strip()

        if not is_valid_youtube_url(url):
            st.error("Please enter a valid YouTube URL.")

        else:
            with st.spinner(
                "Verifying URL and retrieving information..."
            ):

                try:
                    downloader = YouTubeDownloader()
                    info = downloader.fetch_info(url)

                    # Only lock the URL after successful verification.
                    st.session_state.info = info
                    st.session_state.downloaded = False
                    st.session_state.download_error = None
                    st.session_state.playlist_resolutions = None

                    st.rerun()

                except DownloaderError as exc:
                    st.error(str(exc))

# ==================================================
# VERIFIED CONTENT
# ==================================================

elif url_verified:
    st.success("✅ YouTube URL successfully verified!")

if st.session_state.info is not None:

    info = st.session_state.info

    downloader = YouTubeDownloader()

    is_playlist = downloader.is_playlist(info)

    title = info.get("title") or "Unknown title"
    uploader = (
        info.get("uploader")
        or info.get("channel")
        or "Unknown uploader"
    )

    thumbnail = info.get("thumbnail")

    # --------------------------------------------------
    # STEP 2: VIDEO INFORMATION
    # --------------------------------------------------

    st.markdown(
        '<div class="section-heading">📋 2. Content Information</div>',
        unsafe_allow_html=True,
    )

    if thumbnail:
        st.image(thumbnail, use_container_width=True)

    st.markdown(f"### {title}")

    st.caption(f"👤 {uploader}")

    if is_playlist:
        entries = info.get("entries") or []

        entry_count = (
            info.get("playlist_count")
            or len(entries)
        )

        st.info(f"📚 Playlist detected · {entry_count} videos")

    else:
        duration = format_duration(info.get("duration"))

        st.caption(f"⏱️ Duration: {duration}")

    st.divider()

    # --------------------------------------------------
    # STEP 3: DOWNLOAD MODE
    # --------------------------------------------------

    st.markdown(
        '<div class="section-heading">🎨 3. Choose Download Type</div>',
        unsafe_allow_html=True,
    )

    mode_col1, mode_col2 = st.columns(2)

    with mode_col1:
        st.button(
            "🎥 Video",
            key="video_mode_button",
            type=(
                "primary"
                if st.session_state.download_mode == "video"
                else "secondary"
            ),
            disabled=st.session_state.download_mode == "video",
            on_click=select_video_mode,
            use_container_width=True,
        )

    with mode_col2:
        st.button(
            "🔊 Audio",
            key="audio_mode_button",
            type=(
                "primary"
                if st.session_state.download_mode == "audio"
                else "secondary"
            ),
            disabled=st.session_state.download_mode == "audio",
            on_click=select_audio_mode,
            use_container_width=True,
        )

    download_mode = st.session_state.download_mode

    if download_mode == "video":
        st.caption("🎥 Download video with selectable resolution.")
    else:
        st.caption("🔊 Extract audio and save it as MP3.")

    selected_quality = None

    # --------------------------------------------------
    # VIDEO QUALITY
    # --------------------------------------------------

    if download_mode == "video":

        st.markdown("**📺 Video Resolution**")

        if is_playlist:

            if st.session_state.playlist_resolutions is None:

                with st.spinner(
                    "Checking available resolutions in the playlist..."
                ):

                    st.session_state.playlist_resolutions = (
                        downloader.get_common_resolutions(info)
                    )

            resolutions = st.session_state.playlist_resolutions

        else:
            resolutions = downloader.get_video_formats(info)

        if resolutions:

            selected_quality = st.selectbox(
                "Select resolution",
                options=resolutions,
                format_func=lambda value: f"📺 {value}p",
            )

        else:

            st.warning(
                "Could not determine common video resolutions. "
                "The downloader will use a fallback format."
            )

            selected_quality = 1080

    # --------------------------------------------------
    # AUDIO QUALITY
    # --------------------------------------------------

    else:

        st.markdown("**🎵 Audio Quality**")

        if is_playlist:

            audio_qualities = YouTubeDownloader.AUDIO_QUALITIES

            selected_quality = st.selectbox(
                "Select MP3 bitrate",
                options=audio_qualities,
                format_func=lambda value: (
                    "⭐ Best available"
                    if value == "best"
                    else f"🎵 {value} kbps"
                ),
            )

        else:

            audio_formats = downloader.get_audio_formats(info)

            if audio_formats:

                selected_quality = st.selectbox(
                    "Select source audio format",
                    options=audio_formats,
                    format_func=lambda value: value["label"],
                )

            else:

                st.warning(
                    "No separate audio formats were detected. "
                    "The downloader will use the best available audio."
                )

                selected_quality = "best"

        st.caption(
            "Audio will be converted to MP3. "
            "For individual videos, the selected source format is used."
        )

    st.divider()

    # --------------------------------------------------
    # STEP 4: DOWNLOAD DESTINATION
    # --------------------------------------------------

    st.markdown(
        '<div class="section-heading">📁 4. Download Location</div>',
        unsafe_allow_html=True,
    )

    path_col, browse_col = st.columns([4, 1])

    with path_col:

        st.text_input(
            "Download destination",
            key="download_dir",
            placeholder="Leave empty to use your Downloads folder",
            label_visibility="collapsed",
            help=(
                "Enter a custom folder path or leave empty "
                "to use your default Downloads folder."
            ),
        )

    with browse_col:

        st.button(
            "📂 Browse",
            key="browse_button",
            on_click=browse_download_directory,
            use_container_width=True,
        )

    destination = get_destination_path()

    st.caption(f"📍 Destination: `{destination}`")

    if is_playlist:
        st.caption(
            "📚 A folder named after the playlist will be created "
            "inside this destination."
        )
    else:
        st.caption(
            "📄 Your downloaded file will be saved directly "
            "inside this destination."
        )

    st.divider()

    # --------------------------------------------------
    # STEP 5: DOWNLOAD
    # --------------------------------------------------

    st.markdown(
        '<div class="section-heading">⬇️ 5. Download</div>',
        unsafe_allow_html=True,
    )

    if not st.session_state.downloaded:

        if st.button(
            "⬇️ Start Download",
            type="primary",
            use_container_width=True,
        ):

            if selected_quality is None:

                st.error("Please select a download quality.")

            else:

                progress_bar = st.progress(0)
                status_text = st.empty()

                try:

                    destination.mkdir(
                        parents=True,
                        exist_ok=True,
                    )

                    downloader = YouTubeDownloader(destination)

                    def progress_hook(data):
                        """Update progress using yt-dlp download callbacks."""

                        status = data.get("status")

                        if status == "downloading":

                            downloaded = data.get(
                                "downloaded_bytes",
                                0,
                            )

                            total = (
                                data.get("total_bytes")
                                or data.get("total_bytes_estimate")
                            )

                            if total:

                                percentage = min(
                                    downloaded / total,
                                    1.0,
                                )

                                progress_bar.progress(percentage)

                                status_text.text(
                                    f"Downloading... "
                                    f"{percentage * 100:.1f}%"
                                )

                            else:

                                status_text.text(
                                    "Downloading... calculating progress"
                                )

                        elif status == "finished":

                            progress_bar.progress(1.0)

                            status_text.text(
                                "Download finished. Processing file..."
                            )

                    with st.spinner("Preparing your download..."):

                        output_folder = downloader.download(
                            url=st.session_state.url.strip(),
                            info=info,
                            mode=download_mode,
                            quality=selected_quality,
                            progress_callback=progress_hook,
                        )

                    progress_bar.progress(1.0)

                    st.session_state.downloaded = True

                    st.session_state.last_download_folder = str(
                        output_folder
                    )

                    st.session_state.download_error = None

                    st.rerun()

                except DownloaderError as exc:

                    st.session_state.download_error = str(exc)
                    st.error(str(exc))

                except Exception as exc:

                    st.session_state.download_error = str(exc)

                    st.error(
                        f"An unexpected error occurred: {exc}"
                    )

    # --------------------------------------------------
    # DOWNLOAD RESULT
    # --------------------------------------------------

    if st.session_state.downloaded:

        st.success("🎉 Download completed successfully!")

        output_folder = Path(
            st.session_state.last_download_folder
        )

        st.markdown("**📁 Saved location:**")

        st.code(str(output_folder), language=None)

        if st.button(
            "📂 Open Download Folder",
            use_container_width=True,
        ):
            open_folder(output_folder)

        st.button(
            "🔄 Download Another Video",
            on_click=reset_download,
            use_container_width=True,
        )

    # --------------------------------------------------
    # CANCEL / RESET
    # --------------------------------------------------

    else:

        if st.button(
            "↩️ Cancel and Enter Another URL",
            use_container_width=True,
        ):

            reset_download()
            st.rerun()

# ==================================================
# COPYRIGHT FOOTER
# ==================================================

st.divider()

st.markdown(
    """
    <div style="
        text-align: center;
        padding: 0.8rem 0 0.5rem 0;
        opacity: 0.65;
        font-size: 0.85rem;
    ">
        © 2026 <strong>@SimpleFuturistic</strong>. All rights reserved.
        <br>
        Made with ❤️ using Streamlit.
    </div>
    """,
    unsafe_allow_html=True,
)
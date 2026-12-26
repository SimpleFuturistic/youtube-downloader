# 🎬 YouTube Downloader

**A simple, desktop-oriented YouTube downloader built with Python, Streamlit, and yt-dlp.**

Ever wanted a straightforward way to download YouTube videos or entire playlists without dealing with complicated command-line arguments?

This project provides a clean, interactive interface for downloading videos and extracting audio as MP3. Choose your preferred quality, select where your files should go, and let the downloader handle the rest.

Whether you're exploring Streamlit, experimenting with `yt-dlp`, or looking for a small Python project to learn from, feel free to give it a try!

## ✨ Features

- 🔗 **URL Verification** — Fetch and inspect YouTube video or playlist information before downloading.
- 🎥 **Video Downloads** — Download individual videos or entire playlists.
- 🔊 **Audio Extraction** — Extract audio and convert it to MP3.
- 🎚️ **Quality Selection** — Choose available video resolutions and audio source formats, or set MP3 quality for playlist downloads.
- 📁 **Flexible Download Location** — Browse for a destination folder or enter a custom path manually.
- 📂 **Automatic Organization** — Individual downloads go directly into your selected folder, while playlists are organized into dedicated subfolders.
- 📊 **Download Progress** — Keep track of your download progress through the Streamlit interface.
- 🏠 **Default Downloads Folder** — Automatically use your system's Downloads directory when no custom destination is specified.

## 🛠️ Built With

- [Python](https://www.python.org/)
- [Streamlit](https://streamlit.io/)
- [yt-dlp](https://github.com/yt-dlp/yt-dlp)
- [FFmpeg](https://ffmpeg.org/)

## 📋 Requirements

- Python 3.10 or newer
- FFmpeg installed and accessible through your system's `PATH`
- pip

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/SimpleFuturistic/youtube-downloader.git
cd youtube-downloader
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

**Windows (PowerShell):**

```powershell
.venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**

```cmd
.venv\Scripts\activate.bat
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Install FFmpeg

Install FFmpeg separately and make sure its executable is available through your system's `PATH`.

### 6. Run the application

```bash
streamlit run app.py
```

Your browser should open the Streamlit application automatically.

## 📂 Download Organization

The downloader keeps individual downloads and playlist downloads organized.

**Individual downloads:**

```text
Downloads/
├── Video Title [video-id].mp4
└── Another Video [video-id].mp3
```

**Playlist downloads:**

```text
Downloads/
└── My Playlist/
    ├── Video 1 [video-id].mp4
    ├── Video 2 [video-id].mp4
    └── Video 3 [video-id].mp3
```

## ⚠️ Disclaimer

This project is provided for **educational and personal use only**. It is intended as a demonstration of Python application development using Streamlit, yt-dlp, and FFmpeg.

Please be aware of the following:

- **YouTube's Terms of Service:** Downloading content may be restricted by YouTube's Terms of Service. Users are responsible for understanding and complying with the applicable terms.
- **Copyright and Ownership:** Only download content that you own, have permission to download, or are otherwise legally entitled to download. Respect the rights of content creators and copyright holders.
- **Personal Responsibility:** You are solely responsible for how you use this software and for ensuring that your downloads comply with applicable laws and regulations in your jurisdiction.
- **No Affiliation:** This project is an independent, community-developed application and is not affiliated with, endorsed by, or officially associated with YouTube, Google, or the developers of yt-dlp and FFmpeg.

**The author does not encourage copyright infringement, unauthorized redistribution, or any misuse of this software.**

## 🤝 Contributing

Suggestions, bug reports, and improvements are welcome!

If you find an issue or have an idea that could make this project better, feel free to open an issue or submit a pull request.

## 📄 License

This project is licensed under the [MIT License](LICENSE).

Copyright © 2026 SimpleFuturistic.

You are free to use, copy, modify, merge, publish, distribute, sublicense, and sell copies of this software, provided that the original copyright notice and permission notice are included.

See the [LICENSE](LICENSE) file for the full license text.
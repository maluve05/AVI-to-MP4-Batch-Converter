# AVI-to-MP4-Batch-Converter
Converts all .avi files in the source_folder to .mp4 in the dest_folder using ffmpeg
______________________________________________________________________________________________________________________________
# Batch AVI to MP4 Converter

A simple, efficient Python automation script that batch converts `.avi` video files to `.mp4` format using the FFmpeg library.

## 🚀 Features

* **Batch Processing:** Automatically finds all AVI files in a source folder.
* **Smart Conversion:** Converts video to H.264 and audio to AAC (standard MP4 format) for maximum compatibility.
* **Safe Output:** Saves converted files to a separate destination folder, leaving the original files untouched.
* **Windows Compatible:** specific handling for Windows file paths.

## 🛠️ Prerequisites

Before running this script, you must have two things installed:

### 1. Python 3
Ensure you have Python installed. You can check by running:
```bash
python --version

```

### 2. FFmpeg (Crucial)

This script relies on **FFmpeg** to handle the video conversion.

1. Download FFmpeg from [ffmpeg.org](https://ffmpeg.org/download.html) or [gyan.dev](https://www.gyan.dev/ffmpeg/builds/) (Windows).
2. Extract the downloaded folder.
3. **Important:** Add the `bin` folder (where `ffmpeg.exe` is located) to your Windows **System PATH**.
* *To check if it is working:* Open Command Prompt and type `ffmpeg`. If you see version information, you are good to go.



## ⚙️ Configuration

Open `convert_avi.py` in any text editor (Notepad, VS Code, etc.) and scroll to the bottom.

Update the `source_directory` and `destination_directory` variables to match your folders:

```python
# --- CONFIGURATION ---
if __name__ == "__main__":
    # Use r"..." strings to handle Windows backslashes
    source_directory = r"C:\Users\YourName\Desktop\SourceFolder"
    destination_directory = r"C:\Users\YourName\Desktop\DestinationFolder"

```

*Current default paths:*

* **Input:** `C:\Users\malvi\Desktop\Crissandra`
* **Output:** `C:\Users\malvi\Desktop\CrissandraConverted`

## 🏃 usage

1. Open your terminal or Command Prompt.
2. Navigate to the directory containing the script.
3. Run the command:

```bash
python convert_avi.py

```

The script will list every file it finds and print the status of the conversion.

## 📝 Technical Details

The script executes the following FFmpeg command for every file:

```bash
ffmpeg -i input.avi -c:v libx264 -c:a aac -y output.mp4

```

* `-c:v libx264`: Encodes video using the H.264 codec.
* `-c:a aac`: Encodes audio using the AAC codec.
* `-y`: Overwrites the output file if it already exists in the destination folder.
* `-loglevel error`: Keeps the terminal clean by only showing errors.

## 🤝 Contributing

Feel free to fork this repository and submit pull requests if you want to add features like a progress bar (tqdm) or support for other video formats.

## 📄 License

This project is open source and available for personal use.

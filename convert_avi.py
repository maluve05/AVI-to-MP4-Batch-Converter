import os
import subprocess
from pathlib import Path

def convert_avi_to_mp4(source_folder, dest_folder):
    """
    Converts all .avi files in the source_folder to .mp4 in the dest_folder.
    """
    
    # Convert string paths to Path objects for easier handling
    source_path = Path(source_folder)
    dest_path = Path(dest_folder)

    # Create the destination folder if it doesn't exist
    if not dest_path.exists():
        os.makedirs(dest_path)
        print(f"Created destination folder: {dest_path}")

    # Find all .avi files in the source directory
    avi_files = list(source_path.glob("*.avi"))

    if not avi_files:
        print(f"No .avi files found in {source_folder}")
        return

    print(f"Found {len(avi_files)} files to convert...")

    for input_file in avi_files:
        # Construct the output filename
        # This replaces the .avi suffix with .mp4
        output_filename = input_file.stem + ".mp4"
        output_file = dest_path / output_filename

        print(f"Converting: {input_file.name} -> {output_filename}")

        # Construct the FFmpeg command
        # -c:v libx264: Use H.264 video codec
        # -c:a aac: Use AAC audio codec
        # -y: Overwrite output file if it exists
        command = [
            "ffmpeg", 
            "-i", str(input_file),
            "-c:v", "libx264", 
            "-c:a", "aac",
            "-y", 
            "-loglevel", "error", 
            str(output_file)
        ]

        try:
            # Run the command
            subprocess.run(command, check=True)
            print(f"Success: {output_filename}")
        except subprocess.CalledProcessError as e:
            print(f"Error converting {input_file.name}. FFmpeg returned code {e.returncode}")
        except FileNotFoundError:
            print("Error: FFmpeg not found. Please ensure FFmpeg is installed and in your PATH.")
            return

    print("--- Conversion Batch Complete ---")

# --- CONFIGURATION ---
if __name__ == "__main__":
    # Your specific folders
    # We use r"..." to ensure the backslashes in Windows paths are read correctly
    source_directory = r"C:\Users\username\Desktop\FolderName"
    destination_directory = r"C:\Users\username\Desktop\FolderNameConverted"

    convert_avi_to_mp4(source_directory, destination_directory)

    input()

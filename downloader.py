import os
from tkinter import *
from tkinter import messagebox, filedialog, ttk
from yt_dlp import YoutubeDL
import threading

stop_download = False


def browse_folder():
    """Open folder dialog and set download path."""
    folder = filedialog.askdirectory()
    download_path.set(folder)


def download_video():
    """Start video download in a separate thread."""
    global stop_download
    stop_download = False
    progress_bar['value'] = 0
    progress_label.config(text="")

    url = link.get()
    path = download_path.get()

    if url == "":
        messagebox.showerror("Error", "Please enter YouTube URL")
        return

    if path == "":
        messagebox.showerror("Error", "Please select download folder")
        return

    def progress_hook(status):
        """Hook function to handle download progress."""
        global stop_download
        if stop_download:
            raise Exception("Download Stopped by User")
        if status.get('status') == 'downloading':
            total_bytes = status.get('total_bytes') or status.get('total_bytes_estimate')
            downloaded_bytes = status.get('downloaded_bytes', 0)
            if total_bytes:
                percent = downloaded_bytes / total_bytes * 100
                progress_bar['value'] = percent
                progress_label.config(text=f"{percent:.1f}% downloaded")
        elif status.get('status') == 'finished':
            progress_bar['value'] = 100
            progress_label.config(text="Download finished! Processing file...")

    def run():
        global stop_download
        try:
            ydl_opts = {
                'format': 'best',
                'outtmpl': os.path.join(path, '%(title)s.%(ext)s'),
                'progress_hooks': [progress_hook],
                'ffmpeg_location': r"C:\\ffmpeg-2025-11-17-git-e94439e49b-essentials_build\\bin\\ffmpeg.exe"  # <-- full path to ffmpeg.exe
            }
            with YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            if not stop_download:
                messagebox.showinfo("Success", "Download Completed!")
        except Exception as e:
            if not stop_download:
                messagebox.showerror("Error", f"Download Failed:\n{e}")

    threading.Thread(target=run).start()


def stop_download_fn():
    """Stop the ongoing download."""
    global stop_download
    stop_download = True
    messagebox.showwarning("Stopped", "Download canceled manually.")


# -------- GUI ---------
window = Tk()
window.title("YouTube Downloader")
window.geometry("500x320")
window.resizable(False, False)

# URL input
Label(window, text="YouTube Video or Playlist URL:", font=("Arial", 11)).pack(pady=5)
link = Entry(window, width=60, font=("Arial", 11))
link.pack()

# Download folder selection
download_path = StringVar()
Label(window, text="Select Download Folder:", font=("Arial", 11)).pack(pady=5)
frame = Frame(window)
frame.pack()
path_box = Entry(frame, textvariable=download_path, width=45, font=("Arial", 11))
path_box.grid(row=0, column=0, padx=5)
Button(frame, text="Browse", command=browse_folder).grid(row=0, column=1)

# Progress bar
progress_label = Label(window, text="", font=("Arial", 10))
progress_label.pack(pady=5)
progress_bar = ttk.Progressbar(window, orient=HORIZONTAL, length=400, mode='determinate')
progress_bar.pack(pady=5)

# Download & Stop buttons
Button(window, text="Download", command=download_video,
       font=("Arial", 12), bg="#1DB954", fg="white", width=15).pack(pady=10)
Button(window, text="Stop Download", command=stop_download_fn,
       font=("Arial", 12), bg="red", fg="white", width=15).pack(pady=5)

window.mainloop()

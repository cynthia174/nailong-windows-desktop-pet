"""Windows desktop pet for nailong-pet.

Requires Python 3.10+ and Pillow:
    py -m pip install pillow
Run with: pyw windows_pet.pyw
"""
from __future__ import annotations

import os
import subprocess
import sys
import tkinter as tk
from tkinter import messagebox
from pathlib import Path

from PIL import Image, ImageTk


ROOT = Path(__file__).resolve().parent
FRAMES_DIR = ROOT / "Sources" / "NailongPet" / "Resources" / "laugh-hd"
FRAME_NAMES = [name for i in range(9) for name in (f"frame-{i:03d}.png", *( [f"mid-{i:03d}.png"] if i < 8 else [] ))]
FPS_MS = 120
WINDOW_SIZE = 220


class NailongPet:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("奶龙桌宠")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-transparentcolor", "#00ff00")
        self.root.configure(bg="#00ff00")
        self.canvas = tk.Canvas(self.root, width=WINDOW_SIZE, height=WINDOW_SIZE,
                                bg="#00ff00", highlightthickness=0)
        self.canvas.pack()
        self.images = self._load_frames()
        self.item = self.canvas.create_image(WINDOW_SIZE // 2, WINDOW_SIZE // 2,
                                             image=self.images[0])
        self.playing = False
        self.looping = False
        self.frame_index = 0
        self.drag_origin = None
        self._position_bottom_right()
        self.canvas.bind("<Button-1>", self._click)
        self.canvas.bind("<Double-Button-1>", self._double_click)
        self.canvas.bind("<Button-3>", self._menu)
        self.canvas.bind("<B1-Motion>", self._drag)
        self.canvas.bind("<ButtonRelease-1>", lambda _event: setattr(self, "drag_origin", None))

    def _load_frames(self) -> list[ImageTk.PhotoImage]:
        missing = [name for name in FRAME_NAMES if not (FRAMES_DIR / name).exists()]
        if missing:
            raise FileNotFoundError("缺少动画帧: " + ", ".join(missing))
        result = []
        for name in FRAME_NAMES:
            image = self._remove_green_fringe(Image.open(FRAMES_DIR / name).convert("RGBA"))
            image.thumbnail((WINDOW_SIZE, WINDOW_SIZE), Image.Resampling.LANCZOS)
            result.append(ImageTk.PhotoImage(image))
        idle_path = ROOT / "Sources" / "NailongPet" / "Resources" / "windows-idle.png"
        if idle_path.exists():
            idle = self._remove_green_fringe(Image.open(idle_path).convert("RGBA"))
            idle.thumbnail((WINDOW_SIZE, WINDOW_SIZE), Image.Resampling.LANCZOS)
            result[0] = ImageTk.PhotoImage(idle)
        return result

    @staticmethod
    def _remove_green_fringe(image: Image.Image) -> Image.Image:
        """Remove chroma spill only from edge-like green pixels, preserving yellow."""
        px = image.load()
        for y in range(image.height):
            for x in range(image.width):
                r, g, b, a = px[x, y]
                if a and a < 245 and g > max(r, b) * 1.04:
                    spill = min(g - max(r, b), 64)
                    px[x, y] = (r, max(r, g - spill), b, a)
                elif not a:
                    px[x, y] = (0, 0, 0, 0)
        return image

    def _position_bottom_right(self) -> None:
        self.root.update_idletasks()
        x = self.root.winfo_screenwidth() - WINDOW_SIZE - 24
        y = self.root.winfo_screenheight() - WINDOW_SIZE - 48
        self.root.geometry(f"{WINDOW_SIZE}x{WINDOW_SIZE}+{x}+{y}")

    def _click(self, event: tk.Event) -> None:
        self.drag_origin = (event.x_root, event.y_root,
                            self.root.winfo_x(), self.root.winfo_y())
        self.play()

    def _drag(self, event: tk.Event) -> None:
        if not self.drag_origin:
            return
        ox, oy, wx, wy = self.drag_origin
        self.root.geometry(f"+{wx + event.x_root - ox}+{wy + event.y_root - oy}")

    def _double_click(self, _event: tk.Event) -> None:
        self._open_codex()

    def _open_codex(self) -> None:
        candidates = [Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Codex" / "Codex.exe",
                      Path(os.environ.get("PROGRAMFILES", "C:")) / "Codex" / "Codex.exe"]
        for path in candidates:
            if path.exists():
                os.startfile(str(path))
                return
        subprocess.Popen("start codex", shell=True)

    def _menu(self, event: tk.Event) -> None:
        menu = tk.Menu(self.root, tearoff=False)
        menu.add_command(label="暂停动画" if self.looping else "继续动画",
                         command=self.toggle_loop)
        menu.add_command(label="再笑一次", command=self.play)
        menu.add_command(label="打开 Codex", command=self._open_codex)
        menu.add_command(label="回到右下角", command=self._position_bottom_right)
        menu.add_separator()
        menu.add_command(label="退出", command=self.root.destroy)
        menu.tk_popup(event.x_root, event.y_root)

    def play(self) -> None:
        if self.playing:
            self.root.after_cancel(self._timer)
        self.playing = True
        self.frame_index = 0
        self._tick()

    def toggle_loop(self) -> None:
        self.looping = not self.looping
        if self.looping:
            self.play()
        else:
            self.playing = False
            if hasattr(self, "_timer"):
                self.root.after_cancel(self._timer)

    def _tick(self) -> None:
        self.canvas.itemconfigure(self.item, image=self.images[self.frame_index])
        self.frame_index += 1
        if self.frame_index >= len(self.images):
            if self.looping:
                self.frame_index = 0
            else:
                self.playing = False
                self.frame_index = 0
                self.canvas.itemconfigure(self.item, image=self.images[0])
                return
        self._timer = self.root.after(FPS_MS, self._tick)

    def run(self) -> None:
        self.root.mainloop()


if __name__ == "__main__":
    try:
        NailongPet().run()
    except Exception as exc:
        tk.Tk().withdraw()
        messagebox.showerror("奶龙桌宠启动失败", str(exc))
        raise

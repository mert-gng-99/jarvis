import tkinter as tk
from tkinter import font
import threading
import time
import logging

logger = logging.getLogger("jarvis.ui")



class JARVISOverlay:


    def __init__(self):

        self.root = None

        self.is_showing = False

        self._thread = None


        self.title_label = None

        self.date_label = None

        self.todo_label = None

        self.status_label = None

        logger.info("UI Module initialized")




    def show(self, text_datetime="", text_todos="", text_status="ACTIVATING..."):

        if self.is_showing:

            self.update(text_datetime, text_todos, text_status)

            return


        self.is_showing = True

        self._thread = threading.Thread(
            target=self._run_tk,
            args=(text_datetime, text_todos, text_status),
            daemon=True
        )

        self._thread.start()


        while self.root is None:

            time.sleep(0.05)




    def _run_tk(self, text_datetime, text_todos, text_status):

        self.root = tk.Tk()

        self.root.title("JARVIS Overlay")


        self.root.attributes("-fullscreen", True)

        self.root.attributes("-topmost", True)

        self.root.attributes("-alpha", 0.85)


        bg_color = "#000508"

        fg_accent = "#00D4FF"

        fg_text = "#A0E8FF"


        self.root.configure(bg=bg_color)

        self.root.bind("<Escape>", lambda e: self.hide())


        self.hud_canvas = tk.Canvas(self.root, bg=bg_color, highlightthickness=0)

        self.hud_canvas.place(x=0, y=0, relwidth=1, relheight=1)


        def _draw_hud(event=None):

            self.hud_canvas.delete("hud")

            w = self.root.winfo_width()

            h = self.root.winfo_height()

            if w <= 1 or h <= 1: return


            cw, ch = w / 2, h / 2


            for i in range(0, w, 80):

                self.hud_canvas.create_line(i, 0, i, h, fill="#001828", tags="hud")

            for j in range(0, h, 80):

                self.hud_canvas.create_line(0, j, w, j, fill="#001828", tags="hud")


            r = min(w, h) * 0.4

            self.hud_canvas.create_oval(cw-r, ch-r, cw+r, ch+r, outline="#002233", width=2, tags="hud")

            self.hud_canvas.create_oval(cw-r+20, ch-r+20, cw+r-20, ch+r-20, outline="#003545", width=1, dash=(5, 5), tags="hud")

            self.hud_canvas.create_oval(cw-r-30, ch-r-30, cw+r+30, ch+r+30, outline="#001a24", width=3, tags="hud")


            cl = 60

            ll = 80

            self.hud_canvas.create_line(cl, cl+ll, cl, cl, cl+ll, cl, fill=fg_accent, width=3, tags="hud")

            self.hud_canvas.create_line(w-cl-ll, cl, w-cl, cl, w-cl, cl+ll, fill=fg_accent, width=3, tags="hud")

            self.hud_canvas.create_line(cl, h-cl-ll, cl, h-cl, cl+ll, h-cl, fill=fg_accent, width=3, tags="hud")

            self.hud_canvas.create_line(w-cl-ll, h-cl, w-cl, h-cl, w-cl, h-cl-ll, fill=fg_accent, width=3, tags="hud")


            self.hud_canvas.create_text(cl+10, cl-15, text="STARK INDUSTRIES // SYS.INIT: NORMAL", fill=fg_text, font=("Consolas", 10), anchor="w", tags="hud")

            self.hud_canvas.create_text(w-cl-10, h-cl+15, text="TARGET_LOCK: ACTIVE", fill="#FF2A2A", font=("Consolas", 10), anchor="e", tags="hud")

            self.hud_canvas.create_text(cl+10, h-cl+15, text="VOSK_CTR: OK // ONLINE", fill="#00FF90", font=("Consolas", 10), anchor="w", tags="hud")


        self.root.bind("<Configure>", _draw_hud)


        try:

            title_font = font.Font(family="Consolas", size=48, weight="bold")

            normal_font = font.Font(family="Consolas", size=18)

            small_font = font.Font(family="Consolas", size=14)

        except:

            title_font = ("Courier", 48, "bold")

            normal_font = ("Courier", 18)

            small_font = ("Courier", 14)


        main_frame = tk.Frame(self.root, bg=bg_color)

        main_frame.place(relx=0.5, rely=0.5, anchor="center")


        self.title_label = tk.Label(
            main_frame, text="J. A. R. V. I. S.", font=title_font,
            fg=fg_accent, bg=bg_color
        )

        self.title_label.pack(pady=(0, 30))


        self.date_label = tk.Label(
            main_frame, text=text_datetime, font=normal_font,
            fg=fg_text, bg=bg_color
        )

        self.date_label.pack(pady=10)


        self.todo_label = tk.Label(
            main_frame, text=text_todos, font=small_font,
            fg=fg_accent, bg=bg_color, justify=tk.LEFT
        )

        self.todo_label.pack(pady=20)


        commands_text_tr = (
            "⚡ TÜRKÇE KOMUTLAR\n\n"
            "⚙️ AYARLAR\n"
            "  • 'Ayarları aç'\n"
            "  • 'Ekranı aç'\n\n"
            "📝 GÖREVLER\n"
            "  • 'Görev ekle [görev]'\n"
            "  • 'Görev tamamla'\n"
            "  • 'Görevlerim'\n\n"
            "🚀 UYGULAMALAR\n"
            "  • 'Günü başlat'\n"
            "  • 'Oyun modu [oyun]'\n"
            "  • 'Kapat'\n\n"
            "🕒 DİĞER\n"
            "  • 'Saat kaç'\n"
            "  • 'Vazgeç'"
        )


        commands_text_en = (
            "⚡ ENGLISH COMMANDS\n\n"
            "⚙️ SETTINGS\n"
            "  • 'Open the settings'\n"
            "  • 'Open the screen'\n\n"
            "📝 TODOS\n"
            "  • 'Add todo [task]'\n"
            "  • 'Complete task'\n"
            "  • 'Read my tasks'\n\n"
            "🚀 APPS & GAMES\n"
            "  • 'Start my day'\n"
            "  • 'Game mode [game]'\n"
            "  • 'Close app'\n\n"
            "🕒 OTHER\n"
            "  • 'What time is it'\n"
            "  • 'Cancel'"
        )


        commands_frame = tk.Frame(main_frame, bg=bg_color)

        commands_frame.pack(pady=10)


        tk.Label(
            commands_frame, text=commands_text_tr, font=small_font,
            fg="#A0E8FF", bg=bg_color, justify=tk.LEFT
        ).pack(side=tk.LEFT, padx=30)


        tk.Label(
            commands_frame, text=commands_text_en, font=small_font,
            fg="#A0E8FF", bg=bg_color, justify=tk.LEFT
        ).pack(side=tk.LEFT, padx=30)


        self.status_label = tk.Label(
            main_frame, text=text_status, font=small_font,
            fg="#AAAAAA", bg=bg_color
        )

        self.status_label.pack(pady=(20, 0))


        self._last_update = time.time()

        self._check_timeout()


        self.root.mainloop()

        self.is_showing = False

        self.root = None

        logger.info("UI overlay closed")




    def _check_timeout(self):

        if not self.root:

            return


        if time.time() - self._last_update > 15:

            self.hide()

        else:

            self.root.after(1000, self._check_timeout)




    def update(self, text_datetime=None, text_todos=None, text_status=None):

        self._last_update = time.time()


        if not self.root or not self.is_showing:

            return


        try:

            if text_datetime is not None and self.date_label:

                self.date_label.config(text=text_datetime)

            if text_todos is not None and self.todo_label:

                self.todo_label.config(text=text_todos)

            if text_status is not None and self.status_label:

                self.status_label.config(text=text_status)

        except Exception as e:

            logger.error(f"Failed to update UI: {e}")




    def hide(self):

        if self.root:

            self.root.quit()

        self.is_showing = False

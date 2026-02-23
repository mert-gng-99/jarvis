import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import logging
import os

logger = logging.getLogger("jarvis.settings_ui")



class JARVISSettingsUI:


    def __init__(self, config_file="config.json", todos_file="todos.json", on_close_callback=None, language="en"):

        self.config_file = config_file

        self.todos_file = todos_file

        self.on_close_callback = on_close_callback

        self.language = language


        self.texts = {
            "en": {
                "header": "SYS.AUTH: APPROVED // ACCESSING SETTINGS PROTOCOLS...",
                "tab_todos": "Task Viewer (Todos)",
                "tab_apps": "Start My Day (Apps)",
                "tab_games": "Game Mode (Games)",
                "save_btn": "S Y N C   &   A P P L Y",
                "col_name": "Name", "col_enabled": "Enabled", "col_path": "Path",
                "label_name": "NAME:", "label_path": "PATH:",
                "btn_browse": "Browse", "btn_add": "Add", "btn_del": "Delete Selected",
                "btn_toggle": "Toggle Enable",
                "btn_add_todo": "Add Todo", "btn_del_todo": "Delete Selected", "btn_toggle_todo": "Toggle Done",
                "btn_add_game": "Add Game", "btn_del_game": "Delete Selected",
                "msg_incomplete": "Please provide a name and path.",
                "msg_success": "Settings saved successfully! JARVIS will use these on the next activation.",
                "msg_error": "Failed to save settings. Check permissions.",
                "yes": "Yes", "no": "No",
                "status_done": "[v]", "status_pending": "[ ]"
            },
            "tr": {
                "header": "SYS.AUTH: ONAYLI // AYARLARA ERİŞİLİYOR...",
                "tab_todos": "Görev Listesi",
                "tab_apps": "Uygulamalarım",
                "tab_games": "Oyun Modu",
                "save_btn": "K A Y D E T   &   U Y G U L A",
                "col_name": "İsim", "col_enabled": "Aktif", "col_path": "Yol",
                "label_name": "İSİM:", "label_path": "YOL:",
                "btn_browse": "Gözat", "btn_add": "Ekle", "btn_del": "Seçileni Sil",
                "btn_toggle": "Aktif/Pasif",
                "btn_add_todo": "Görev Ekle", "btn_del_todo": "Seçileni Sil", "btn_toggle_todo": "Tamamlandı",
                "btn_add_game": "Oyun Ekle", "btn_del_game": "Seçileni Sil",
                "msg_incomplete": "Lütfen isim ve yol girin.",
                "msg_success": "Ayarlar başarıyla kaydedildi! JARVIS bir sonraki çalıştırmada bunları kullanacak.",
                "msg_error": "Ayarlar kaydedilemedi. İzinleri kontrol edin.",
                "yes": "Evet", "hayır": "Hayır",
                "status_done": "[x]", "status_pending": "[ ]"
            }
        }


        self.t = self.texts.get(language, self.texts["en"])


        self.config = self._load_json(self.config_file, {})

        self.todos_data = self._load_json(self.todos_file, {"todos": []})


        self.apps = self.config.get("apps", [])

        self.games = self.config.get("games", [])

        self.todos = self.todos_data.get("todos", [])


        self.root = None




    def _load_json(self, path, default):

        try:

            if os.path.exists(path):

                with open(path, "r", encoding="utf-8") as f:

                    return json.load(f)

        except Exception as e:

            logger.error(f"Failed to load {path}: {e}")

        return default




    def _save_json(self, path, data):

        try:

            with open(path, "w", encoding="utf-8") as f:

                json.dump(data, f, indent=4)

            return True

        except Exception as e:

            logger.error(f"Failed to save {path}: {e}")

            return False




    def show(self):

        self.root = tk.Tk()

        self.root.title("STARK INDUSTRIES // JARVIS SETTINGS")

        self.root.geometry("850x650")

        self.root.minsize(700, 500)


        self.root.configure(bg="#000508")


        style = ttk.Style()

        try:

            style.theme_use('clam')

        except:

            pass


        style.configure(".", background="#000508", foreground="#A0E8FF", font=("Consolas", 10))

        style.configure("TNotebook", background="#000508", borderwidth=0)

        style.configure("TNotebook.Tab", background="#001828", foreground="#00D4FF",
                        font=("Consolas", 11, "bold"), padding=[15, 5])

        style.map("TNotebook.Tab", background=[("selected", "#003A5A")], foreground=[("selected", "#ffffff")])


        style.configure("TFrame", background="#000508")

        style.configure("TButton", background="#001a24", foreground="#00D4FF",
                        font=("Consolas", 10, "bold"), borderwidth=1, bordercolor="#00D4FF")

        style.map("TButton", background=[("active", "#003A5A")], foreground=[("active", "#ffffff")])

        style.configure("TLabel", background="#000508", foreground="#A0E8FF", font=("Consolas", 10))


        style.configure("Treeview", background="#000A14", fieldbackground="#000A14",
                        foreground="#A0E8FF", rowheight=28, borderwidth=1, bordercolor="#00D4FF",
                        font=("Consolas", 10))

        style.configure("Treeview.Heading", background="#001828", foreground="#00D4FF",
                        font=("Consolas", 11, "bold"), borderwidth=1, bordercolor="#00D4FF")

        style.map("Treeview", background=[('selected', '#004A7A')], foreground=[('selected', '#ffffff')])


        self.root.protocol("WM_DELETE_WINDOW", self._on_closing)


        header = tk.Label(self.root, text=self.t["header"],
                          font=("Consolas", 11, "bold"), fg="#00FF90", bg="#000508", anchor="w")

        header.pack(fill="x", padx=10, pady=(10, 0))


        notebook = ttk.Notebook(self.root)

        notebook.pack(pady=(10, 0), expand=True, fill="both")


        self.frame_todos = ttk.Frame(notebook)

        self.frame_apps = ttk.Frame(notebook)

        self.frame_games = ttk.Frame(notebook)

        notebook.add(self.frame_todos, text=self.t["tab_todos"])

        notebook.add(self.frame_apps, text=self.t["tab_apps"])

        notebook.add(self.frame_games, text=self.t["tab_games"])


        self._setup_todos_tab()

        self._setup_apps_tab()

        self._setup_games_tab()


        bottom_frame = tk.Frame(self.root, bg="#000508")

        bottom_frame.pack(side="bottom", fill="x", pady=10)


        save_btn = ttk.Button(bottom_frame, text=self.t["save_btn"], command=self._save_all)

        save_btn.pack(pady=10, ipadx=20, ipady=5)


        self.root.mainloop()




    def _on_closing(self):

        if self.on_close_callback:

            self.on_close_callback()

        self.root.destroy()




    def _setup_todos_tab(self):

        list_frame = tk.Frame(self.frame_todos, bg="#000508")

        list_frame.pack(fill="both", expand=True, padx=20, pady=20)


        self.todo_listbox = tk.Listbox(list_frame, font=("Consolas", 12), bg="#000A14", fg="#A0E8FF",
                                       selectbackground="#004A7A", selectforeground="#ffffff",
                                       highlightthickness=1, highlightbackground="#00D4FF", relief="flat")

        self.todo_listbox.pack(side="left", fill="both", expand=True)


        scrollbar = tk.Scrollbar(list_frame, bg="#001828", troughcolor="#000508")

        scrollbar.pack(side="right", fill="y")

        self.todo_listbox.config(yscrollcommand=scrollbar.set)

        scrollbar.config(command=self.todo_listbox.yview)


        self._refresh_todos_list()


        ctrl_frame = tk.Frame(self.frame_todos, bg="#000508")

        ctrl_frame.pack(fill="x", padx=20, pady=(0, 20))


        self.new_todo_var = tk.StringVar()

        entry = tk.Entry(ctrl_frame, textvariable=self.new_todo_var, width=40, font=("Consolas", 12),
                         bg="#000A14", fg="#A0E8FF", insertbackground="#00D4FF", relief="flat",
                         highlightthickness=1, highlightbackground="#00D4FF")

        entry.pack(side="left", padx=5, ipady=4)


        add_btn = ttk.Button(ctrl_frame, text=self.t["btn_add_todo"], command=self._add_todo)

        add_btn.pack(side="left", padx=5)


        del_btn = ttk.Button(ctrl_frame, text=self.t["btn_del_todo"], command=self._del_todo)

        del_btn.pack(side="left", padx=5)


        tog_btn = ttk.Button(ctrl_frame, text=self.t["btn_toggle_todo"], command=self._toggle_todo)

        tog_btn.pack(side="left", padx=5)




    def _refresh_todos_list(self):

        self.todo_listbox.delete(0, tk.END)

        for t in self.todos:

            status = self.t["status_done"] if t.get("done") else self.t["status_pending"]

            title = t.get("title", "Unnamed")

            self.todo_listbox.insert(tk.END, f"{status} {title}")




    def _add_todo(self):

        title = self.new_todo_var.get().strip()

        if not title: return


        new_id = 1

        if self.todos:

            new_id = max(t.get("id", 0) for t in self.todos) + 1


        self.todos.append({"id": new_id, "title": title, "done": False})

        self.new_todo_var.set("")

        self._refresh_todos_list()




    def _del_todo(self):

        sel = self.todo_listbox.curselection()

        if sel:

            idx = sel[0]

            del self.todos[idx]

            self._refresh_todos_list()




    def _toggle_todo(self):

        sel = self.todo_listbox.curselection()

        if sel:

            idx = sel[0]

            self.todos[idx]["done"] = not self.todos[idx].get("done", False)

            self._refresh_todos_list()




    def _setup_apps_tab(self):

        self.app_tree = ttk.Treeview(self.frame_apps, columns=(self.t["col_name"], self.t["col_enabled"], self.t["col_path"]), show="headings")

        self.app_tree.heading(self.t["col_name"], text=self.t["col_name"])

        self.app_tree.heading(self.t["col_enabled"], text=self.t["col_enabled"])

        self.app_tree.heading(self.t["col_path"], text=self.t["col_path"])


        self.app_tree.column(self.t["col_name"], width=150)

        self.app_tree.column(self.t["col_enabled"], width=80)

        self.app_tree.column(self.t["col_path"], width=500)

        self.app_tree.pack(fill="both", expand=True, padx=20, pady=20)


        self._refresh_apps_list()


        ctrl_frame = tk.Frame(self.frame_apps, bg="#000508")

        ctrl_frame.pack(fill="x", padx=20, pady=(0, 20))


        tk.Label(ctrl_frame, text=self.t["label_name"], font=("Consolas", 10, "bold"), fg="#00D4FF", bg="#000508").pack(side="left")

        self.app_name_var = tk.StringVar()

        tk.Entry(ctrl_frame, textvariable=self.app_name_var, width=15, font=("Consolas", 11),
                 bg="#000A14", fg="#A0E8FF", insertbackground="#00D4FF", relief="flat", highlightthickness=1, highlightbackground="#00D4FF").pack(side="left", padx=(5, 10), ipady=3)


        tk.Label(ctrl_frame, text=self.t["label_path"], font=("Consolas", 10, "bold"), fg="#00D4FF", bg="#000508").pack(side="left")

        self.app_path_var = tk.StringVar()

        tk.Entry(ctrl_frame, textvariable=self.app_path_var, width=30, font=("Consolas", 11),
                 bg="#000A14", fg="#A0E8FF", insertbackground="#00D4FF", relief="flat", highlightthickness=1, highlightbackground="#00D4FF").pack(side="left", padx=(5, 5), ipady=3)


        browse_btn = ttk.Button(ctrl_frame, text=self.t["btn_browse"], command=lambda: self._browse_exe(self.app_path_var))

        browse_btn.pack(side="left", padx=5)


        add_btn = ttk.Button(ctrl_frame, text=self.t["btn_add"], command=self._add_app)

        add_btn.pack(side="left", padx=5)


        del_btn = ttk.Button(ctrl_frame, text=self.t["btn_del"], command=self._del_app)

        del_btn.pack(side="right", padx=5)


        tog_btn = ttk.Button(ctrl_frame, text=self.t["btn_toggle"], command=self._toggle_app)

        tog_btn.pack(side="right", padx=5)




    def _refresh_apps_list(self):

        for item in self.app_tree.get_children():

            self.app_tree.delete(item)

        for i, a in enumerate(self.apps):

            self.app_tree.insert("", "end", iid=str(i), values=(
                a.get("name", ""),
                self.t["yes"] if a.get("enabled", True) else self.t["no"],
                a.get("path", "")
            ))




    def _browse_exe(self, string_var):

        filepath = filedialog.askopenfilename(
            title="Select Executable",
            filetypes=(("Executables", "*.exe"), ("All files", "*.*"))
        )

        if filepath:

            string_var.set(filepath)




    def _add_app(self):

        name = self.app_name_var.get().strip()

        path = self.app_path_var.get().strip()

        if not name or not path:

            messagebox.showwarning("Incomplete", self.t["msg_incomplete"])

            return


        self.apps.append({"name": name, "path": path, "enabled": True})

        self.app_name_var.set("")

        self.app_path_var.set("")

        self._refresh_apps_list()




    def _del_app(self):

        sel = self.app_tree.selection()

        if sel:

            idx = int(sel[0])

            del self.apps[idx]

            self._refresh_apps_list()




    def _toggle_app(self):

        sel = self.app_tree.selection()

        if sel:

            idx = int(sel[0])

            self.apps[idx]["enabled"] = not self.apps[idx].get("enabled", True)

            self._refresh_apps_list()




    def _setup_games_tab(self):

        self.game_tree = ttk.Treeview(self.frame_games, columns=(self.t["col_name"], self.t["col_path"]), show="headings")

        self.game_tree.heading(self.t["col_name"], text=self.t["col_name"])

        self.game_tree.heading(self.t["col_path"], text=self.t["col_path"])


        self.game_tree.column(self.t["col_name"], width=150)

        self.game_tree.column(self.t["col_path"], width=580)

        self.game_tree.pack(fill="both", expand=True, padx=20, pady=20)


        self._refresh_games_list()


        ctrl_frame = tk.Frame(self.frame_games, bg="#000508")

        ctrl_frame.pack(fill="x", padx=20, pady=(0, 20))


        tk.Label(ctrl_frame, text=self.t["label_name"], font=("Consolas", 10, "bold"), fg="#00D4FF", bg="#000508").pack(side="left")

        self.game_name_var = tk.StringVar()

        tk.Entry(ctrl_frame, textvariable=self.game_name_var, width=15, font=("Consolas", 11),
                 bg="#000A14", fg="#A0E8FF", insertbackground="#00D4FF", relief="flat", highlightthickness=1, highlightbackground="#00D4FF").pack(side="left", padx=(5, 10), ipady=3)


        tk.Label(ctrl_frame, text=self.t["label_path"], font=("Consolas", 10, "bold"), fg="#00D4FF", bg="#000508").pack(side="left")

        self.game_path_var = tk.StringVar()

        tk.Entry(ctrl_frame, textvariable=self.game_path_var, width=35, font=("Consolas", 11),
                 bg="#000A14", fg="#A0E8FF", insertbackground="#00D4FF", relief="flat", highlightthickness=1, highlightbackground="#00D4FF").pack(side="left", padx=(5, 5), ipady=3)


        browse_btn = ttk.Button(ctrl_frame, text=self.t["btn_browse"], command=lambda: self._browse_exe(self.game_path_var))

        browse_btn.pack(side="left", padx=5)


        add_btn = ttk.Button(ctrl_frame, text=self.t["btn_add_game"], command=self._add_game)

        add_btn.pack(side="left", padx=5)


        del_btn = ttk.Button(ctrl_frame, text=self.t["btn_del_game"], command=self._del_game)

        del_btn.pack(side="right", padx=5)




    def _refresh_games_list(self):

        for item in self.game_tree.get_children():

            self.game_tree.delete(item)

        for i, g in enumerate(self.games):

            self.game_tree.insert("", "end", iid=str(i), values=(
                g.get("name", ""),
                g.get("path", "")
            ))




    def _add_game(self):

        name = self.game_name_var.get().strip()

        path = self.game_path_var.get().strip()

        if not name or not path:

            messagebox.showwarning("Incomplete", self.t["msg_incomplete"])

            return


        self.games.append({"name": name, "path": path})

        self.game_name_var.set("")

        self.game_path_var.set("")

        self._refresh_games_list()




    def _del_game(self):

        sel = self.game_tree.selection()

        if sel:

            idx = int(sel[0])

            del self.games[idx]

            self._refresh_games_list()




    def _save_all(self):

        self.config["apps"] = self.apps

        self.config["games"] = self.games

        self.todos_data["todos"] = self.todos


        res1 = self._save_json(self.config_file, self.config)

        res2 = self._save_json(self.todos_file, self.todos_data)


        if res1 and res2:

            messagebox.showinfo("Success", self.t["msg_success"])

            self._on_closing()

        else:

            messagebox.showerror("Error", self.t["msg_error"])




if __name__ == "__main__":

    import argparse

    parser = argparse.ArgumentParser()

    parser.add_argument("--lang", "--language", default="en")

    args = parser.parse_args()

    language = args.lang


    app = JARVISSettingsUI(language=language)

    app.show()

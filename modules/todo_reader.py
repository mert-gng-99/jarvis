import json
import logging
import os

logger = logging.getLogger("jarvis.todo_reader")



class TodoReader:


    def __init__(self, config: dict):

        self.todos_file = config.get("todos_file", "todos.json")

        self.todos = []

        self._load_todos()

        logger.info(f"TodoReader initialized. File: '{self.todos_file}'")




    def _load_todos(self):

        try:

            if not os.path.exists(self.todos_file):

                logger.warning(f"Todos file not found: {self.todos_file}")

                self.todos = []

                return


            with open(self.todos_file, "r", encoding="utf-8") as f:

                data = json.load(f)


            self.todos = data.get("todos", [])

            logger.info(f"Loaded {len(self.todos)} todo(s) from file.")

        except json.JSONDecodeError as e:

            logger.error(f"Failed to parse todos file: {e}")

            self.todos = []

        except Exception as e:

            logger.error(f"Failed to load todos: {e}")

            self.todos = []




    def refresh(self):

        self._load_todos()




    def get_pending_todos(self) -> list[dict]:

        return [t for t in self.todos if not t.get("done", False)]




    def get_done_todos(self) -> list[dict]:

        return [t for t in self.todos if t.get("done", False)]




    def get_pending_count(self) -> int:

        return len(self.get_pending_todos())




    def get_summary_text(self) -> str:

        self.refresh()

        pending = self.get_pending_todos()

        count = len(pending)


        if count == 0:

            return "You have no pending tasks, Sir. Your schedule is clear."


        if count == 1:

            task_title = pending[0].get("title", "untitled task")

            return f"You have 1 pending task, Sir. That is: {task_title}."


        lines = [f"You have {count} pending tasks, Sir."]

        for i, task in enumerate(pending, 1):

            title = task.get("title", "untitled task")

            lines.append(f"Task {i}: {title}.")


        return " ".join(lines)




    def add_todo(self, title: str) -> bool:

        try:

            max_id = max((t.get("id", 0) for t in self.todos), default=0)

            new_todo = {"id": max_id + 1, "title": title, "done": False}

            self.todos.append(new_todo)

            self._save_todos()

            logger.info(f"Added todo: '{title}'")

            return True

        except Exception as e:

            logger.error(f"Failed to add todo: {e}")

            return False




    def complete_todo(self, todo_id: int) -> bool:

        for todo in self.todos:

            if todo.get("id") == todo_id:

                todo["done"] = True

                self._save_todos()

                logger.info(f"Completed todo #{todo_id}: '{todo.get('title')}'")

                return True

        logger.warning(f"Todo #{todo_id} not found.")

        return False




    def _save_todos(self):

        try:

            with open(self.todos_file, "w", encoding="utf-8") as f:

                json.dump({"todos": self.todos}, f, indent=4, ensure_ascii=False)

            logger.info("Todos saved to file.")

        except Exception as e:

            logger.error(f"Failed to save todos: {e}")

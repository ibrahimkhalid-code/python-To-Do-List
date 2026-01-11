import sqlite3
from datetime import datetime
import tkinter as tk
from tkinter import messagebox, simpledialog


class TaskManager:
    def __init__(self, db_name="tasks.db"):
        self.db_name = db_name
        self.create_table()

    # create table method
    def create_table(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                status TEXT DEFAULT 'pending',
                created_at TEXT
            )
        """
        )
        conn.commit()
        conn.close()

    # add task method
    def add_task(self, title, description):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO tasks (title, description, created_at) VALUES (?, ?, ?)",
            (title, description, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
        conn.commit()
        conn.close()

    # get tasks method
    def get_tasks(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tasks")
        tasks = cursor.fetchall()
        conn.close()
        return tasks

    # complete task method
    def complete_task(self, task_id):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("UPDATE tasks SET status='Completed' WHERE id=?", (task_id,))
        conn.commit()
        conn.close()

    # delete task method
    def delete_task(self, task_id):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE id=?", (task_id,))
        conn.commit()
        conn.close()

    # update task method
    def update_task(self, task_id, new_title, new_description, new_status):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE tasks SET title=?, description=?, status=? WHERE id=?",
            (new_title, new_description, new_status, task_id),
        )
        conn.commit()
        conn.close()


class TodoGUI:
    def __init__(self, root):
        self.manager = TaskManager()
        self.root = root
        self.root.title("To-Do App")

        # Listbox
        self.task_listbox = tk.Listbox(root, width=60, height=15)
        self.task_listbox.pack(pady=10)
        self.task_listbox.bind("<<ListboxSelect>>", self.show_description)

        # Label
        self.description_label = tk.Label(root, text="", fg="blue")
        self.description_label.pack(pady=5)
        self.status_label = tk.Label(root, text="", fg="red")
        self.status_label.pack(pady=5)

        # Control buttons
        tk.Button(root, text="Add Task", command=self.add_task).pack(pady=2)
        tk.Button(root, text="Complete Task", command=self.complete_task).pack(pady=2)
        tk.Button(root, text="Delete Task", command=self.delete_task).pack(pady=2)
        tk.Button(root, text="Update Task", command=self.update_task).pack(pady=2)
        tk.Button(root, text="Refresh", command=self.show_tasks).pack(pady=2)

        self.show_tasks()

    def show_tasks(self):
        self.task_listbox.delete(0, tk.END)
        tasks = self.manager.get_tasks()
        for task in tasks:
            status = task[3]
            status_icon = "C" if status == "Completed" else "P"
            self.task_listbox.insert(tk.END, f"{task[0]} - {task[1]} [{status_icon}]")

    def show_description(self, event):
        selected = self.task_listbox.curselection()
        if not selected:
            self.description_label.config(text="")
            self.status_label.config(text="")
            return
        task_id = int(self.task_listbox.get(selected[0]).split(" - ")[0])
        tasks = self.manager.get_tasks()
        for task in tasks:
            if task[0] == task_id:
                self.description_label.config(text=f"Description: {task[2]}")
                self.status_label.config(text=f"Status: {task[3]}")
                break

    def add_task(self):
        title = simpledialog.askstring("Title", "Enter task title:")
        if not title:
            return
        description = simpledialog.askstring("Description", "Enter task description:")
        self.manager.add_task(title, description)
        self.show_tasks()

    def complete_task(self):
        selected = self.task_listbox.curselection()
        if not selected:
            messagebox.showwarning("Warning", "Select a task first!")
            return
        task_id = int(self.task_listbox.get(selected[0]).split(" - ")[0])
        self.manager.complete_task(task_id)
        self.show_tasks()

    def delete_task(self):
        selected = self.task_listbox.curselection()
        if not selected:
            messagebox.showwarning("Warning", "Select a task first!")
            return
        task_id = int(self.task_listbox.get(selected[0]).split(" - ")[0])
        self.manager.delete_task(task_id)
        self.show_tasks()

    def update_task(self):
        selected = self.task_listbox.curselection()
        if not selected:
            messagebox.showwarning("Warning", "Select a task first!")
            return
        task_id = int(self.task_listbox.get(selected[0]).split(" - ")[0])

        new_title = simpledialog.askstring("Update Title", "Enter new title:")
        if not new_title:
            return
        new_description = simpledialog.askstring(
            "Update Description", "Enter new description:"
        )
        new_status = simpledialog.askstring(
            "Update Status", "Enter new status (pending/Completed):"
        )

        self.manager.update_task(task_id, new_title, new_description, new_status)
        self.show_tasks()


if __name__ == "__main__":
    root = tk.Tk()
    app = TodoGUI(root)
    root.mainloop()

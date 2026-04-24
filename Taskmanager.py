
import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

DATA_FILE = "tasks.json"

# ---------- Data Functions ----------

def load_tasks():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []

def save_tasks(tasks):
    with open(DATA_FILE, "w") as f:
        json.dump(tasks, f, indent=2)

def get_next_id(tasks):
    if not tasks:
        return 1
    return max(t["id"] for t in tasks) + 1

# ---------- Main App ----------

class TaskManager(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Task Management Dashboard")
        self.geometry("900x600")
        self.resizable(True, True)
        self.configure(bg="#f0f4f8")

        self.tasks = load_tasks()
        self.selected_id = None

        self.build_ui()
        self.refresh_table()

    def build_ui(self):
        # Title bar
        title_frame = tk.Frame(self, bg="#2563eb", pady=12)
        title_frame.pack(fill="x")
        tk.Label(title_frame, text="Task Management Dashboard",
                 bg="#2563eb", fg="white",
                 font=("Arial", 18, "bold")).pack()

        # Main body
        body = tk.Frame(self, bg="#f0f4f8")
        body.pack(fill="both", expand=True, padx=20, pady=15)

        # Left: Form
        form_frame = tk.LabelFrame(body, text="Add / Edit Task",
                                   bg="#f0f4f8", fg="#1e3a5f",
                                   font=("Arial", 11, "bold"),
                                   padx=10, pady=10)
        form_frame.pack(side="left", fill="y", padx=(0, 15))

        def label(text):
            tk.Label(form_frame, text=text, bg="#f0f4f8",
                     fg="#374151", font=("Arial", 10)).pack(anchor="w", pady=(8, 2))

        # Title
        label("Task Title:")
        self.title_var = tk.StringVar()
        tk.Entry(form_frame, textvariable=self.title_var,
                 width=28, font=("Arial", 10)).pack(fill="x", ipady=4)

        # Description
        label("Description:")
        self.desc_box = tk.Text(form_frame, height=4, width=28,
                                font=("Arial", 10), wrap="word")
        self.desc_box.pack(fill="x")

        # Priority
        label("Priority:")
        self.priority_var = tk.StringVar(value="Medium")
        ttk.Combobox(form_frame, textvariable=self.priority_var,
                     values=["High", "Medium", "Low"],
                     state="readonly", width=26).pack(fill="x")

        # Status
        label("Status:")
        self.status_var = tk.StringVar(value="Pending")
        ttk.Combobox(form_frame, textvariable=self.status_var,
                     values=["Pending", "In Progress", "Completed"],
                     state="readonly", width=26).pack(fill="x")

        # Due Date
        label("Due Date (YYYY-MM-DD):")
        self.due_var = tk.StringVar()
        tk.Entry(form_frame, textvariable=self.due_var,
                 width=28, font=("Arial", 10)).pack(fill="x", ipady=4)

        # Buttons
        btn_frame = tk.Frame(form_frame, bg="#f0f4f8")
        btn_frame.pack(fill="x", pady=(15, 0))

        tk.Button(btn_frame, text="Add Task", command=self.add_task,
                  bg="#2563eb", fg="white", font=("Arial", 10, "bold"),
                  relief="flat", cursor="hand2", pady=6).pack(fill="x", pady=(0, 6))

        tk.Button(btn_frame, text="Update Task", command=self.update_task,
                  bg="#7c3aed", fg="white", font=("Arial", 10, "bold"),
                  relief="flat", cursor="hand2", pady=6).pack(fill="x", pady=(0, 6))

        tk.Button(btn_frame, text="Delete Task", command=self.delete_task,
                  bg="#dc2626", fg="white", font=("Arial", 10, "bold"),
                  relief="flat", cursor="hand2", pady=6).pack(fill="x", pady=(0, 6))

        tk.Button(btn_frame, text="Clear Form", command=self.clear_form,
                  bg="#6b7280", fg="white", font=("Arial", 10, "bold"),
                  relief="flat", cursor="hand2", pady=6).pack(fill="x")

        # Right: Table
        table_frame = tk.LabelFrame(body, text="All Tasks",
                                    bg="#f0f4f8", fg="#1e3a5f",
                                    font=("Arial", 11, "bold"))
        table_frame.pack(side="left", fill="both", expand=True)

        columns = ("ID", "Title", "Priority", "Status", "Due Date")
        self.table = ttk.Treeview(table_frame, columns=columns,
                                  show="headings", height=20)

        widths = [40, 220, 90, 110, 110]
        for col, w in zip(columns, widths):
            self.table.heading(col, text=col)
            self.table.column(col, width=w, anchor="center")
        self.table.column("Title", anchor="w")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical",
                                  command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)

        self.table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.table.bind("<<TreeviewSelect>>", self.on_select)

        # Status bar
        self.status_bar = tk.Label(self, text="", bg="#e2e8f0",
                                   fg="#374151", font=("Arial", 9),
                                   anchor="w", padx=10)
        self.status_bar.pack(fill="x", side="bottom", ipady=4)

    # ---------- CRUD ----------

    def add_task(self):
        title = self.title_var.get().strip()
        if not title:
            messagebox.showwarning("Missing Title", "Please enter a task title.")
            return

        task = {
            "id":          get_next_id(self.tasks),
            "title":       title,
            "description": self.desc_box.get("1.0", "end").strip(),
            "priority":    self.priority_var.get(),
            "status":      self.status_var.get(),
            "due_date":    self.due_var.get().strip(),
            "created_at":  datetime.now().strftime("%Y-%m-%d %H:%M")
        }
        self.tasks.append(task)
        save_tasks(self.tasks)
        self.refresh_table()
        self.clear_form()
        self.status_bar.config(text="Task added successfully.")

    def update_task(self):
        if self.selected_id is None:
            messagebox.showinfo("No Selection", "Please select a task from the table first.")
            return

        title = self.title_var.get().strip()
        if not title:
            messagebox.showwarning("Missing Title", "Task title cannot be empty.")
            return

        for t in self.tasks:
            if t["id"] == self.selected_id:
                t["title"]       = title
                t["description"] = self.desc_box.get("1.0", "end").strip()
                t["priority"]    = self.priority_var.get()
                t["status"]      = self.status_var.get()
                t["due_date"]    = self.due_var.get().strip()
                break

        save_tasks(self.tasks)
        self.refresh_table()
        self.clear_form()
        self.status_bar.config(text="Task updated successfully.")

    def delete_task(self):
        if self.selected_id is None:
            messagebox.showinfo("No Selection", "Please select a task to delete.")
            return

        task = next((t for t in self.tasks if t["id"] == self.selected_id), None)
        if task:
            confirm = messagebox.askyesno(
                "Confirm Delete",
                "Are you sure you want to delete this task:\n\n" + task["title"]
            )
            if confirm:
                self.tasks = [t for t in self.tasks if t["id"] != self.selected_id]
                save_tasks(self.tasks)
                self.refresh_table()
                self.clear_form()
                self.status_bar.config(text="Task deleted.")

    def on_select(self, event=None):
        selected = self.table.selection()
        if not selected:
            return
        task_id = int(self.table.item(selected[0])["values"][0])
        task = next((t for t in self.tasks if t["id"] == task_id), None)
        if task:
            self.selected_id = task_id
            self.title_var.set(task["title"])
            self.desc_box.delete("1.0", "end")
            self.desc_box.insert("1.0", task.get("description", ""))
            self.priority_var.set(task["priority"])
            self.status_var.set(task["status"])
            self.due_var.set(task.get("due_date", ""))
            self.status_bar.config(text="Task loaded. Edit and click Update Task.")

    def clear_form(self):
        self.selected_id = None
        self.title_var.set("")
        self.desc_box.delete("1.0", "end")
        self.priority_var.set("Medium")
        self.status_var.set("Pending")
        self.due_var.set("")

    def refresh_table(self):
        self.table.delete(*self.table.get_children())
        for t in self.tasks:
            self.table.insert("", "end", values=(
                t["id"],
                t["title"],
                t["priority"],
                t["status"],
                t.get("due_date", "")
            ))
        self.status_bar.config(text="Total tasks: " + str(len(self.tasks)))


# ---------- Run ----------

if __name__ == "__main__":
    app = TaskManager()
    app.mainloop()
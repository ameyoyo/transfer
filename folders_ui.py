import tkinter as tk
from tkinter import ttk
import os


class DirectorySelector:

    def __init__(self, root, directory):
        self.root = root
        self.root.title("Select Files")
        self.root.geometry("700x550")
        self.root.configure(bg="#1e1e1e")

        self.directory = os.path.abspath(directory)
        self.checked_states = {}
        self._setup_style()

        # Main Container

        main_frame = ttk.Frame(root, padding=15)
        main_frame.pack(fill="both", expand=True)

        # Scrollbar
        tree_scroll = ttk.Scrollbar(main_frame)
        tree_scroll.pack(side="right", fill="y")

        self.tree = ttk.Treeview(
            main_frame,
            show="tree",
            selectmode="none",
            yscrollcommand=tree_scroll.set
        )
        self.tree.pack(fill="both", expand=True)
        tree_scroll.config(command=self.tree.yview)

        # Checkbox Icons
        self.unchecked_img = tk.PhotoImage(width=16, height=16)
        self.checked_img = tk.PhotoImage(width=16, height=16)
        self._draw_checkbox(self.unchecked_img, False)
        self._draw_checkbox(self.checked_img, True)

        # Initial Population
        self.root_node = self.tree.insert("", "end", text=self.directory, open=True,
                                          values=(self.directory,), image=self.unchecked_img)
        self.checked_states[self.root_node] = False
        self._populate_tree(self.root_node, self.directory)

        # Bindings
        self.tree.bind("<Button-1>", self._handle_click)

        # Bottom bar
        bottom_frame = ttk.Frame(root, padding=(15, 10))
        bottom_frame.pack(fill="x")

        self.ok_button = ttk.Button(bottom_frame, text="OK", command=self._on_ok)
        self.ok_button.pack(side="right", padx=5)

        self.select_all_btn = ttk.Button(bottom_frame, text="Select All", command=self._toggle_all)
        self.select_all_btn.pack(side="right", padx=5)
        self.all_selected = False

    def _setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#2b2b2b", foreground="#ffffff",
                        fieldbackground="#2b2b2b", rowheight=28, borderwidth=0)
        style.map("Treeview", background=[("selected", "#3a3a3a")])
        style.configure("TButton", padding=5)

    def _draw_checkbox(self, image, checked):
        color = "#4CAF50" if checked else "#555555"
        image.put(color, to=(2, 2, 14, 14))
        if checked:
            image.put("#ffffff", to=(5, 7, 11, 9))

    def _populate_tree(self, parent, path):
        try:
            items = sorted(os.listdir(path))
            for item in items:
                full_path = os.path.join(path, item)
                node = self.tree.insert(parent, "end", text=item,
                                        values=(full_path,), image=self.unchecked_img)
                self.checked_states[node] = False
                if os.path.isdir(full_path):
                    self._populate_tree(node, full_path)
        except PermissionError:
            pass

    def _handle_click(self, event):
        item_id = self.tree.identify_row(event.y)
        element = self.tree.identify_element(event.x, event.y)

        # Only toggle if the user clicks the 'image' (checkbox) or 'text'
        # If element is 'tree' (the expand arrow), we return and do nothing
        if element in ("image", "text"):
            new_state = not self.checked_states.get(item_id, False)
            self._set_check_recursive(item_id, new_state)

    def _set_check_recursive(self, item_id, state):
        self.checked_states[item_id] = state
        img = self.checked_img if state else self.unchecked_img
        self.tree.item(item_id, image=img)

        for child in self.tree.get_children(item_id):
            self._set_check_recursive(child, state)

    def _toggle_all(self):
        """Switches between selecting everything and selecting nothing."""
        self.all_selected = not self.all_selected
        self._set_check_recursive(self.root_node, self.all_selected)
        self.select_all_btn.config(text="Deselect All" if self.all_selected else "Select All")

    def _on_ok(self):
        self.result = []
        for item_id, is_checked in self.checked_states.items():
            if is_checked:
                path = self.tree.item(item_id, "values")[0]
                if os.path.isfile(path):
                    self.result.append(path)
        self.root.destroy()

    def get_result(self):
        return getattr(self, "result", [])


def select_directory_contents(directory):
    root = tk.Tk()
    app = DirectorySelector(root, directory)
    root.mainloop()
    return app.get_result()


if __name__ == "__main__":
    selected = select_directory_contents(r"C:\users\uz\desktop")
    print(f"\nSelected {len(selected)} files:")
    for f in selected:
        print(f)
"""Main GUI application entry point."""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional
from ..client import F1ApiClient
from ..engine import LeaderboardEngine


class F1LeaderboardGUI:
    """Main GUI window for F1 Leaderboard application."""

    def __init__(self, root: tk.Tk):
        """Initialize the GUI.
        
        Args:
            root: Root tkinter window.
        """
        self.root = root
        self.root.title("F1 Leaderboard")
        self.root.geometry("800x600")
        
        # Initialize backend components
        self.api_client = F1ApiClient()
        self.engine = LeaderboardEngine(self.api_client)
        
        self._setup_ui()

    def _setup_ui(self):
        """Set up the user interface components."""
        # Title
        title_label = ttk.Label(
            self.root, 
            text="F1 Driver Standings", 
            font=("Arial", 20, "bold")
        )
        title_label.pack(pady=20)
        
        # Refresh button
        refresh_btn = ttk.Button(
            self.root, 
            text="Refresh Data", 
            command=self._load_leaderboard
        )
        refresh_btn.pack(pady=10)
        
        # Treeview for leaderboard
        columns = ("Position", "Driver", "Constructor", "Points", "Wins")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150, anchor="center")
        
        self.tree.pack(pady=20, padx=20, fill=tk.BOTH, expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(self.root, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Load initial data
        self._load_leaderboard()

    def _load_leaderboard(self):
        """Load and display leaderboard data."""
        try:
            # Clear existing data
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Fetch new data
            standings = self.engine.get_current_leaderboard()
            
            # Populate treeview
            for driver in standings:
                self.tree.insert("", tk.END, values=(
                    driver["position"],
                    driver["driver_name"],
                    driver["constructor"],
                    driver["points"],
                    driver["wins"]
                ))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load leaderboard: {str(e)}")

    def run(self):
        """Start the GUI main loop."""
        self.root.mainloop()


def main():
    """Entry point for the application."""
    root = tk.Tk()
    app = F1LeaderboardGUI(root)
    app.run()


if __name__ == "__main__":
    main()

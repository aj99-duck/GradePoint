"""Launch GradePoint: python main.py"""
import customtkinter as ctk
from core.database import Database
from ui.app import GradePointApp


def main():
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    app = GradePointApp(Database())
    app.mainloop()


if __name__ == "__main__":
    main()

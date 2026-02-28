import tkinter as tk
from gui import WeatherGUI

API_KEY = "a696f9459525284760d0cd74e3fb4fca"

if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherGUI(root, API_KEY)
    root.mainloop()
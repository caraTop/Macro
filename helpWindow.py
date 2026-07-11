import tkinter as tk


HELP_TEXT = """HOW TO USE THE MACRO

1. Choose a NumPad bind from the list on the left.
2. Edit its JSON in the text box.
3. Click Save changes. Invalid JSON or unsupported actions will not be saved.
4. Click Macro to enable the binds, then press the corresponding NumPad key.
5. Click Macro again to stop listening.

EDITING BINDS

Each file contains a JSON list. Actions run from top to bottom. Every action must
contain exactly a "type" and a "key".

Keyboard key or text:
[
  {
    "type": "keyboard",
    "key": "a"
  }
]

Strings longer than one character are typed as text. Supported special keys
include tab, esc, and print_screen. Put ctrl, shift, alt, or cmd immediately
before another keyboard action to create a key combination.

Wait:
{
  "type": "wait",
  "key": 0.5
}

The wait value is measured in seconds.

Mouse click:
{
  "type": "mouse",
  "key": {
    "x": 300,
    "y": 200,
    "button": "left",
    "count": 1
  }
}

Mouse drag or hold:
{
  "type": "mouse",
  "key": {
    "start": {"x": 300, "y": 200},
    "end": {"x": 700, "y": 200},
    "button": "left",
    "count": 1
  }
}

GETTING MOUSE COORDINATES

Click Get cords, then click the desired location on the screen. The formatted
coordinate appears beside the button. Click the coordinate field to select it,
then press Ctrl+C. It can be pasted directly into a drag action's "start" or
"end" value. For a normal click action, copy its x and y numbers.

FILE NAMES

Numeric JSON filenames are Windows virtual-key codes. NumPad 0 through NumPad 9
use codes 96 through 105. Files are detected automatically when the program
starts.
"""


def addHelpButton(root):
    help_window = None

    def openHelp():
        nonlocal help_window
        if help_window is not None and help_window.winfo_exists():
            help_window.lift()
            help_window.focus_force()
            return

        help_window = tk.Toplevel(root)
        help_window.title("Macro Help")
        help_window.geometry("680x620")
        help_window.minsize(480, 360)
        help_window.transient(root)

        container = tk.Frame(help_window)
        container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        scrollbar = tk.Scrollbar(container)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        instructions = tk.Text(
            container,
            wrap=tk.WORD,
            font=("Segoe UI", 10),
            padx=10,
            pady=10,
            yscrollcommand=scrollbar.set,
        )
        instructions.insert("1.0", HELP_TEXT)
        instructions.config(state=tk.DISABLED)
        instructions.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=instructions.yview)

        tk.Button(help_window, text="Close", command=help_window.destroy).pack(
            pady=(0, 10)
        )

    footer = tk.Frame(root)
    footer.pack(side=tk.BOTTOM, fill=tk.X, padx=8, pady=(0, 8))
    tk.Button(footer, text="Help", command=openHelp).pack(side=tk.LEFT)


from pynput import keyboard
from pynput import mouse
from pynput.keyboard import Controller, Key
from pynput.mouse import Button, Controller as MouseController
import time
import json
import tkinter as tk
from tkinter import messagebox
import fileReader as FR
from helpWindow import addHelpButton
from pathlib import Path


def allJsons():
    def keypadOrder(path):
        try:
            virtual_key = int(path.stem)
        except ValueError:
            return (1, 0, path.name)
        return (0, virtual_key, path.name)

    return sorted(Path("UnicodeStarters").glob("*.json"), key=keypadOrder)


jsonFiles = allJsons()
pathKeypad = {
    int(path.stem): path
    for path in jsonFiles
    if path.stem.isdigit()
}
macroKeys = {}


kb = Controller()
ms = MouseController()
listener = None

delay = 0.05
altKeys = {"print_screen", "tab","esc"}
modKeys = {"ctrl", "shift", "alt", "cmd"}

def pressKey(key):
    try:
        vk = key.vk
        if vk in macroKeys:
            useMacro(macroKeys[vk])
    except AttributeError:
        pass

def updateListenerLabel(text="OFF", color="#444444"):
    listenerStatus.config(text=text, bg=color)
def stopListener():
    global listener
    if listener != None:
        listener.stop()
    listener = None
def getMouseCords(x, y, button=None, pressed=True):
    if not pressed:
        return
    stopListener()
    root.after(0, updateListenerLabel)
    formattedCords = json.dumps({"x": int(x), "y": int(y)})
    root.after(0, lambda: cordsText.set(formattedCords))


# Windows numpad virtual-key codes:
# NumPad 0 = 96, NumPad 1 = 97, ..., NumPad 9 = 105


def useMacro(sequence):
    i = 0
    while i < len(sequence):
        item = sequence[i] 
        if item["type"] == "wait":
            time.sleep(item["key"])
            i += 1
        elif item["type"] == "mouse":
            # mouse macro
            mouseUse(item)
            i += 1
        elif (item["key"] in modKeys 
        and i + 1 < len(sequence)):
            # combo of keys macro
            nextItem = sequence[i + 1]
            modKeyUse(item,nextItem)
            i += 2
        else:
            # normal key/write macro
            keyUse(item)
            i += 1

def modKeyUse(item,nextItem):
    with kb.pressed(Key[item["key"]]):
        keyUse(nextItem)
    time.sleep(delay)
def keyUse(item):
    if item["key"] in altKeys:
        item["key"] = Key[item["key"]]
    if isinstance(item["key"], str) and len(item["key"]) > 1:
        kb.type(item["key"])
    else:
        kb.press(item["key"])
        kb.release(item["key"])
    time.sleep(delay)
def mouseUse(item): 
    stats = item["key"] 
    if ("x" in stats and "y" in stats
    and isinstance(stats["x"],int) and isinstance(stats["y"],int)): 
        ms.position = (int(stats["x"]), int(stats["y"])) 
        ms.click(Button[stats["button"]], stats["count"]) 
        time.sleep(delay) 
    elif ("start" in stats and "end" in stats
    and isinstance(stats["start"],dict) and isinstance(stats["end"],dict)): 
        ms.position = (int(stats["start"]["x"]), int(stats["start"]["y"])) 
        ms.press(Button[stats["button"]]) 
        ms.position = (int(stats["end"]["x"]), int(stats["end"]["y"]))
        time.sleep(delay)
        ms.release(Button[stats["button"]])


def ToggleListener():
    global listener

    if listener == None:
        listener = keyboard.Listener(on_press=pressKey)
        listener.start()
        updateListenerLabel("MACRO ON", "#2ecc71")
    else:
        stopListener()
        updateListenerLabel()
def GetCordsButton():
    global listener

    if listener == None:
        listener = mouse.Listener(on_click=getMouseCords)
        listener.start()
        updateListenerLabel("GET CORDS ON", "#3498db")
    else:
        stopListener()
        updateListenerLabel()


def jsonDisplayName(path):
    try:
        virtual_key = int(path.stem)
    except ValueError:
        return path.name
    if 96 <= virtual_key <= 105:
        numpad_number = virtual_key - 96
        return f"NumPad {numpad_number}  —  {path.name}"
    return path.name


def openSelectedJson(event=None):
    selection = jsonList.curselection()
    if not selection:
        return
    path = jsonFiles[selection[0]]
    try:
        data = FR.LoadFile(path)
    except (OSError, json.JSONDecodeError) as error:
        messagebox.showerror("Cannot open JSON", str(error))
        return
    jsonEditor.delete("1.0", tk.END)
    jsonEditor.insert("1.0", json.dumps(data, ensure_ascii=False, indent=2))
    selectedPath.set(str(path))
    editorStatus.config(text=f"Editing {path.name}", fg="#333333")


def saveSelectedJson():
    selection = jsonList.curselection()
    if not selection:
        messagebox.showwarning("No file selected", "Select a JSON file first.")
        return
    path = jsonFiles[selection[0]]
    try:
        data = json.loads(jsonEditor.get("1.0", tk.END))
    except json.JSONDecodeError as error:
        messagebox.showerror(
            "Invalid JSON",
            f"Line {error.lineno}, column {error.colno}: {error.msg}",
        )
        return

    valid, error = FR.ValidateMacro(data)
    if not valid:
        messagebox.showerror("Invalid macro format", error)
        return

    try:
        FR.SaveFile(data, path)
    except OSError as error:
        messagebox.showerror("Cannot save JSON", str(error))
        return

    try:
        macroKeys[int(path.stem)] = data
    except ValueError:
        pass
    jsonEditor.delete("1.0", tk.END)
    jsonEditor.insert("1.0", json.dumps(data, ensure_ascii=False, indent=2))
    editorStatus.config(text=f"Saved {path.name}", fg="#16803a")



root = tk.Tk()
root.title("Macro")
root.geometry("760x520")

controls = tk.Frame(root)
controls.pack(fill=tk.X, padx=8, pady=8)

listenerStatus = tk.Label(controls, text="OFF", bg="#444444", fg="white", width=14)
listenerStatus.pack(side=tk.LEFT)

turnMacro = tk.Button(controls, text="Macro", command=ToggleListener)
turnMacro.config(padx=2)
turnMacro.pack(side=tk.LEFT, padx=(8, 0))

getCords = tk.Button(controls, text="Get cords", command=GetCordsButton)
getCords.pack(side=tk.LEFT, padx=(8, 0))

cordsText = tk.StringVar(value='{"x": 0, "y": 0}')
cordsValue = tk.Entry(
    controls,
    textvariable=cordsText,
    state="readonly",
    readonlybackground="white",
    width=24,
)
cordsValue.pack(side=tk.LEFT, padx=(8, 0))
cordsValue.bind(
    "<Button-1>",
    lambda event: root.after(0, lambda: event.widget.selection_range(0, tk.END)),
)

editorFrame = tk.Frame(root)
editorFrame.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))

jsonList = tk.Listbox(editorFrame, width=18, exportselection=False)
for jsonPath in jsonFiles:
    jsonList.insert(tk.END, jsonDisplayName(jsonPath))
jsonList.pack(side=tk.LEFT, fill=tk.Y)
jsonList.bind("<<ListboxSelect>>", openSelectedJson)

rightPanel = tk.Frame(editorFrame)
rightPanel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(8, 0))
selectedPath = tk.StringVar()
tk.Label(rightPanel, textvariable=selectedPath, anchor="w").pack(fill=tk.X)
jsonEditor = tk.Text(rightPanel, wrap=tk.NONE, undo=True, font=("Consolas", 10))
jsonEditor.pack(fill=tk.BOTH, expand=True, pady=(4, 6))

editorFooter = tk.Frame(rightPanel)
editorFooter.pack(fill=tk.X)
editorStatus = tk.Label(editorFooter, text="Select a JSON file", anchor="w")
editorStatus.pack(side=tk.LEFT, fill=tk.X, expand=True)
tk.Button(editorFooter, text="Save changes", command=saveSelectedJson).pack(side=tk.RIGHT)

addHelpButton(root)

if __name__ == "__main__":
    for i in pathKeypad:
        macroKeys[i] = FR.LoadFile(pathKeypad[i])
    root.mainloop()

from pathlib import Path


def select_csv_file():
    """
    Select a CSV file using Tkinter.
    Fall back to manual entry if unavailable.
    """
    root = None
    try:
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk()
        root.withdraw()
        root.update()
        selected = filedialog.askopenfilename(
            title="Select Student Dataset",
            filetypes=[
                ("CSV Files", "*.csv")
            ]
        )
        if selected:
            return Path(selected)
        return None
    except (ImportError, RuntimeError):
        print("\nGraphical file selection unavailable.")
    except Exception as error:
        print(f"\nFile selection unavailable: {error}")
    finally:
        if root is not None:
            try:
                root.destroy()
            except Exception:
                pass
    manual_path = input(
        "Enter CSV file path: "
    ).strip().strip("'\"")
    if manual_path:
        return Path(manual_path).expanduser()
    return None

# COD E-commerce Profitability GUI

This small GUI wraps the existing calculator logic and provides a simple desktop interface using Tkinter or CustomTkinter (if installed).

Requirements
- Python 3.8+
- Optional: `customtkinter` for a modern UI. If not installed, the app falls back to the standard `ttk` widgets.
- `matplotlib` for charts (optional but recommended).

Install (PowerShell):

```powershell
python -m pip install -r requirements.txt
```

Run (PowerShell):

```powershell
python gui.py
```

Notes
- If you get a `TclError` related to Tk on Windows, install the official Python installer from python.org which bundles Tcl/Tk.
- The GUI lives in `gui.py`. The original Streamlit app is left intact in `cod_calculator.py`.

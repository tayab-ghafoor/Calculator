import tkinter as tk
import math
import re



class Calculater:
    def __init__(self): 
        self.window = tk.Tk()
        self.window.title("Calculator")
        # allow horizontal resizing so long numbers stay on one line
        self.window.resizable(True, False)
        # settings and state
        self.settings_window = None
        self.use_degrees = tk.BooleanVar(self.window, value=False)
        self.volume = tk.IntVar(self.window, value=50)
        self.more_shown = False
        self.trig_frame = None
        # Entry (display)
        # increase width to reduce chance of wrapping/overflow
        self.entry = tk.Entry(self.window, width=28, borderwidth=5, font=("Helvetica", 20), justify='right')
        self.entry.grid(row=0, column=0, columnspan=4, padx=8, pady=8, sticky='we')
        self.create_buttons()
        self.bind_keys()
    def create_buttons(self):
        buttons = [
            '7', '8', '9', '/',
            '4', '5', '6', 'x',
            '1', '2', '3', '-',
            '0', '.', '=', '+',
        ]

        btn_font = ("Helvetica", 14)
        # reserve row 1 for Settings and More buttons, row 2 for optional trig panel
        row_val = 3
        # Settings button (left) and More button (right)
        settings_btn = tk.Button(self.window, text="Settings", font=("Helvetica", 10), width=8,
                                 command=self.open_settings)
        settings_btn.grid(row=1, column=0, padx=4, pady=4, sticky='w')
        more_btn = tk.Button(self.window, text="More", font=("Helvetica", 10), width=8,
                             command=self.toggle_more)
        more_btn.grid(row=1, column=3, padx=4, pady=4, sticky='e')

        # prepare placeholders for buttons so we can swap labels/commands
        self.button_widgets = []
        col_val = 0
        for i, button in enumerate(buttons):
            btn = tk.Button(self.window, text=button, font=btn_font, width=4, height=4,
                            command=lambda button=button: self.click_button(button))
            btn.grid(row=row_val, column=col_val, padx=4, pady=4, sticky='nsew')
            self.button_widgets.append(btn)
            col_val += 1
            if col_val > 3:
                col_val = 0
                row_val += 1

        # configure grid weights so buttons resize evenly if window is resized
        for c in range(4):
            self.window.columnconfigure(c, weight=1)
        for r in range(1, row_val + 1):
            self.window.rowconfigure(r, weight=1)

        # Add Clear and Delete buttons once below the number/operator buttons
        tk.Button(self.window, text="C", font=btn_font, width=10, command=self.clear_entry).grid(row=row_val, column=0, columnspan=2, padx=4, pady=4, sticky='nsew')
        tk.Button(self.window, text="DEL", font=btn_font, width=10, command=self.delete_char).grid(row=row_val,  column=2,  columnspan=2, padx=4, pady=4, sticky='nsew')

    def bind_keys(self):
        # Evaluate on Enter
        self.window.bind('<Return>', lambda e: self.evaluate())
        self.window.bind('<KP_Enter>', lambda e: self.evaluate())
        # Backspace deletes last char
        self.window.bind('<BackSpace>', lambda e: self.delete_char())
        # Escape clears
        self.window.bind('<Escape>', lambda e: self.clear_entry())
        # Handle normal key presses (numbers and operators)
        self.window.bind('<Key>', self.on_key)
    def insert_function(self, name):
        if name == 'pi':
            self.entry.insert(tk.END, str(math.pi))
        else:
            self.entry.insert(tk.END, name + '(')
    def click_button(self, button):
        if button == '=':
            self.evaluate()
        else:
            # insert '*' if user clicked a multiplication button shown as '*'
            self.entry.insert(tk.END, button)

    def toggle_more(self):
        if getattr(self, 'more_shown', False):
            # switch back to normal labels
            normal = ['7', '8', '9', '/', '4', '5', '6', 'x', '1', '2', '3', '-', '0', '.', '=', '+']
            for w, lab in zip(self.button_widgets, normal):
                w.config(text=lab, command=lambda lab=lab: self.click_button(lab))
            self.more_shown = False
        else:
            # swap main buttons to trig/inverse labels
            trig = ['sin', 'cos', 'tan', 'cot', 'sec', 'csc', 'asin', 'acos', 'atan', 'acot', 'asec', 'acsc', 'pi', 'e', '(', ')']
            for w, lab in zip(self.button_widgets, trig):
                if lab in ('pi', 'e'):
                    w.config(text=lab, command=lambda lab=lab: self.insert_const(lab))
                elif lab in ('(', ')'):
                    w.config(text=lab, command=lambda lab=lab: self.click_button(lab))
                else:
                    w.config(text=lab, command=lambda lab=lab: self.insert_function(lab))
            self.more_shown = True

    def insert_const(self, name):
        if name == 'pi':
            self.entry.insert(tk.END, str(math.pi))
        elif name == 'e':
            self.entry.insert(tk.END, str(math.e))

    def open_settings(self):
        # open a small settings window with a volume control
        if self.settings_window and tk.Toplevel.winfo_exists(self.settings_window):
            self.settings_window.lift()
            return
        self.settings_window = tk.Toplevel(self.window)
        self.settings_window.title("Settings")
        self.settings_window.resizable(False, False)
        tk.Label(self.settings_window, text="Volume").pack(padx=8, pady=(8, 0))
        scale = tk.Scale(self.settings_window, from_=0, to=100, orient='horizontal', variable=self.volume)
        scale.pack(padx=8, pady=8)
        # Degree mode checkbox
        deg_chk = tk.Checkbutton(self.settings_window, text="Use degrees for trig", variable=self.use_degrees)
        deg_chk.pack(padx=8, pady=(0, 8))
        tk.Button(self.settings_window, text="Close", command=self.settings_window.destroy).pack(pady=(0, 8))

    def evaluate(self):
        expr = self.entry.get()
        # normalize common symbols
        expr = expr.replace('×', '*').replace('x', '*')
        # allow space-separated function calls like 'cos 0' -> 'cos(0)'
        expr = re.sub(r"\b(?P<f>sin|cos|tan|csc|sec|cot|asin|acos|atan|acsc|asec|acot)\s+(?P<arg>\([^)]*\)|-?\d+(?:\.\d+)?)",
                      r"\g<f>(\g<arg>)",
                      expr)
        try:
            # Use a restricted eval environment with math functions available
            # include trig functions and also implement sec/csc/cot and their inverses
            # wrap trig functions to support optional degree mode
            use_deg = bool(self.use_degrees.get())
            def _wrap(f):
                if use_deg:
                    return lambda x, f=f: f(math.radians(x))
                return f
            def _wrap_inv(f):
                if use_deg:
                    return lambda x, f=f: math.degrees(f(x))
                return f

            safe_names = {
                'sin': _wrap(math.sin),
                'cos': _wrap(math.cos),
                'tan': _wrap(math.tan),
                'asin': _wrap_inv(math.asin),
                'acos': _wrap_inv(math.acos),
                'atan': _wrap_inv(math.atan),
                'pi': math.pi,
                'e': math.e,
                'sqrt': math.sqrt,
                'degrees': math.degrees,
                'radians': math.radians,
            }
            # add derived trig functions (respect degree mode wrappers)
            safe_names.update({
                'sec': (lambda f: (lambda x: 1 / f(x)))(_wrap(math.cos)),
                'csc': (lambda f: (lambda x: 1 / f(x)))(_wrap(math.sin)),
                'cot': (lambda f: (lambda x: 1 / f(x)))(_wrap(math.tan)),
                'asec': (lambda f: (lambda x: _wrap_inv(math.acos)(1 / x)))(math.acos),
                'acsc': (lambda f: (lambda x: _wrap_inv(math.asin)(1 / x)))(math.asin),
                'acot': (lambda f: (lambda x: _wrap_inv(math.atan)(1 / x)))(math.atan),
            })
            # allow common names
            safe_names.update({'abs': abs})
            result = eval(expr, {"__builtins__": None}, safe_names)
            self.entry.delete(0, tk.END)
            self.entry.insert(tk.END, str(result))
        except Exception:
            self.entry.delete(0, tk.END)
            self.entry.insert(tk.END, "Error")

    def on_key(self, event):
        # allow digits, operators and dot; map 'x' to '*'
        char = event.char
        if not char:
            return
        if char in '0123456789+-*/.()':
            self.entry.insert(tk.END, char)
        elif char in 'x×X':
            self.entry.insert(tk.END, '*')
        elif char == '=':
            self.evaluate()
    def clear_entry(self):
        self.entry.delete(0, tk.END)
    def delete_char(self):
        current = self.entry.get()
        self.entry.delete(0,tk.END)
        self.entry.insert(tk.END, current[:-1])
    def run(self):
        self.window.mainloop()
if __name__ == "__main__":
    calculater = Calculater()
    calculater.run()
                                                  
        
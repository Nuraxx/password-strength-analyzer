import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import checker
import generator


def make_report(info):
    """Convert analysis info into simple multi-line text."""

    lines = []

    strength = info.get("strength", "-")
    score = info.get("score", 0)
    max_score = info.get("max_score", 7)

    lines.append(f"Strength: {strength} (score {score}/{max_score})")
    lines.append(f"Estimated crack time (fast attacker): {info.get('crack_time', '-')}")

    warning = info.get("warning", "")
    if warning:
        lines.append(f"Warning: {warning}")
    else:
        lines.append("Warning: -")

    # (Optional) show the other crack times in the details box.
    crack_times = info.get("crack_times", {})
    if crack_times:
        lines.append("")
        lines.append("Crack time details:")
        lines.append(f"- Online (throttled): {crack_times.get('online_throttling_100_per_hour', '-')}")
        lines.append(f"- Online (no throttle): {crack_times.get('online_no_throttling_10_per_second', '-')}")
        lines.append(f"- Offline (slow hashing): {crack_times.get('offline_slow_hashing_1e4_per_second', '-')}")
        lines.append(f"- Offline (fast hashing): {crack_times.get('offline_fast_hashing_1e10_per_second', '-')}")
    lines.append("")

    lines.append(f"Length: {info['length']} characters")
    lines.append(
        f"Uppercase letters: {'Yes' if info['upper'] > 0 else 'No'} ({info['upper']})"
    )
    lines.append(
        f"Lowercase letters: {'Yes' if info['lower'] > 0 else 'No'} ({info['lower']})"
    )
    lines.append(f"Numbers: {'Yes' if info['digit'] > 0 else 'No'} ({info['digit']})")
    lines.append(
        f"Special characters: {'Yes' if info['special'] > 0 else 'No'} ({info['special']})"
    )

    lines.append("")
    lines.append("Why it might be weak:")

    reasons = info.get("reasons", [])
    if reasons:
        for r in reasons:
            lines.append(f"- {r}")
    else:
        lines.append("- No obvious weak points found.")

    lines.append("")
    lines.append("Suggestions:")

    if info["suggestions"]:
        for s in info["suggestions"]:
            lines.append(f"- {s}")
    else:
        lines.append("- Looks good! No suggestions.")

    return "\n".join(lines)


def main():
    win = tk.Tk()
    win.title("Password Strength Analyzer")
    win.geometry("560x650")
    win.resizable(False, False)

    pw_var = tk.StringVar()
    show_var = tk.IntVar(value=0)
    dark_var = tk.IntVar(value=0)

    # We'll keep the last report text so we can save it to a file.
    last_report = ""

    # Store generated passwords (simple history, newest first).
    history = []

    # Default colors (we fill these after widgets exist)
    default_bg = None
    default_fg = None
    default_entry_bg = None
    default_entry_fg = None
    default_box_bg = None
    default_box_fg = None

    # --- UI callbacks ---
    def toggle_show():
        # This changes the Entry from hidden (*) to visible text.
        if show_var.get() == 1:
            pw_entry.config(show="")
        else:
            pw_entry.config(show="*")

    def apply_theme():
        """Very basic dark mode toggle (kept simple on purpose)."""

        if dark_var.get() == 1:
            bg = "#222222"
            fg = "#eeeeee"
            entry_bg = "#333333"
            entry_fg = fg
            box_bg = "#333333"
            box_fg = fg
            select_bg = "#555555"
        else:
            bg = default_bg
            fg = default_fg
            entry_bg = default_entry_bg
            entry_fg = default_entry_fg
            box_bg = default_box_bg
            box_fg = default_box_fg
            select_bg = "#c0c0c0"

        win.config(bg=bg)
        options_frame.config(bg=bg)
        btn_frame.config(bg=bg)
        btn_frame2.config(bg=bg)
        bar_frame.config(bg=bg)

        lbl_enter.config(bg=bg, fg=fg)
        lbl_details.config(bg=bg, fg=fg)
        lbl_history.config(bg=bg, fg=fg)
        crack_label.config(bg=bg, fg=fg)
        bar_label.config(bg=bg, fg=fg)
        score_label.config(bg=bg, fg=fg)

        # Strength label uses red/orange/green, so we only change bg.
        strength_label.config(bg=bg)
        warning_label.config(bg=bg)

        show_cb.config(bg=bg, fg=fg, activebackground=bg, activeforeground=fg, selectcolor=bg)
        dark_cb.config(bg=bg, fg=fg, activebackground=bg, activeforeground=fg, selectcolor=bg)

        pw_entry.config(bg=entry_bg, fg=entry_fg, insertbackground=entry_fg)
        output_box.config(
            bg=box_bg,
            fg=box_fg,
            insertbackground=box_fg,
        )
        history_box.config(
            bg=box_bg,
            fg=box_fg,
            selectbackground=select_bg,
            selectforeground=box_fg,
        )

    def update_history_box():
        """Refresh the history Listbox."""

        history_box.delete(0, tk.END)
        for pw in history:
            history_box.insert(tk.END, pw)

    def add_to_history(pw):
        # Newest first
        history.insert(0, pw)
        if len(history) > 10:
            history.pop()
        update_history_box()

    def copy_password():
        pw = pw_var.get()
        if pw.strip() == "":
            messagebox.showinfo("Copy Password", "Nothing to copy yet.")
            return

        win.clipboard_clear()
        win.clipboard_append(pw)
        messagebox.showinfo("Copy Password", "Password copied to clipboard.")

    def save_result():
        """Save the current analysis report to a text file."""

        nonlocal last_report
        if last_report.strip() == "":
            messagebox.showinfo("Save Result", "Please check a password first.")
            return

        path = filedialog.asksaveasfilename(
            title="Save result as...",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
        )
        if path == "":
            return

        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(last_report)
            messagebox.showinfo("Save Result", "Saved successfully.")
        except Exception as e:
            messagebox.showerror("Save Result", f"Could not save file:\n{e}")

    def check_password():
        nonlocal last_report
        pw = pw_var.get()

        if pw.strip() == "":
            messagebox.showinfo("Password Strength Analyzer", "Please enter a password first.")
            return

        info = checker.analyze_password(pw)
        if info.get("error"):
            messagebox.showerror("Missing library", info["error"])
            return

        strength = info["strength"]
        score = info["score"]
        max_score = info.get("max_score", 7)

        strength_label.config(text=f"Strength: {strength} (score {score}/{max_score})")

        # Simple colors (not fancy styling)
        if strength == "Weak":
            strength_label.config(fg="red")
        elif strength == "Medium":
            strength_label.config(fg="orange")
        else:
            strength_label.config(fg="green")

        crack_label.config(
            text=f"Estimated crack time (fast attacker): {info.get('crack_time', '-')}"
        )

        # Show zxcvbn feedback warning (if any)
        warning = info.get("warning", "")
        if warning:
            warning_label.config(text=f"Warning: {warning}", fg="red")
        else:
            # Use the current label fg so it looks ok in light/dark mode.
            warning_label.config(text="", fg=crack_label.cget("fg"))

        # Update progress bar
        strength_bar.config(maximum=max_score)
        strength_bar["value"] = score
        score_label.config(text=f"Score: {score}/{max_score}")

        report = make_report(info)
        last_report = report

        output_box.config(state="normal")
        output_box.delete("1.0", tk.END)
        output_box.insert(tk.END, report)
        output_box.config(state="disabled")

    def generate_new():
        # Generate a password and put it in the entry.
        pw = generator.generate_password(12)
        pw_var.set(pw)

        # Save to history (only generated passwords)
        add_to_history(pw)

        # Optional: auto-check so the user immediately sees the result
        check_password()

    # --- Layout ---
    lbl_enter = tk.Label(win, text="Enter a password:")
    lbl_enter.grid(row=0, column=0, padx=10, pady=(12, 5), sticky="w")

    pw_entry = tk.Entry(win, textvariable=pw_var, width=35, show="*")
    pw_entry.grid(row=1, column=0, padx=10, pady=5, sticky="w")
    pw_entry.focus()

    options_frame = tk.Frame(win)
    options_frame.grid(row=2, column=0, padx=10, pady=(0, 10), sticky="w")

    show_cb = tk.Checkbutton(options_frame, text="Show password", variable=show_var, command=toggle_show)
    show_cb.grid(row=0, column=0, padx=(0, 20), sticky="w")

    dark_cb = tk.Checkbutton(options_frame, text="Dark mode", variable=dark_var, command=apply_theme)
    dark_cb.grid(row=0, column=1, sticky="w")

    btn_frame = tk.Frame(win)
    btn_frame.grid(row=3, column=0, padx=10, pady=5, sticky="w")

    tk.Button(btn_frame, text="Check strength", width=14, command=check_password).grid(
        row=0, column=0, padx=(0, 8)
    )
    tk.Button(btn_frame, text="Generate password", width=16, command=generate_new).grid(
        row=0, column=1, padx=(0, 8)
    )
    tk.Button(btn_frame, text="Copy password", width=12, command=copy_password).grid(row=0, column=2)

    btn_frame2 = tk.Frame(win)
    btn_frame2.grid(row=4, column=0, padx=10, pady=(0, 8), sticky="w")
    tk.Button(btn_frame2, text="Save result to file", width=16, command=save_result).grid(
        row=0, column=0
    )

    strength_label = tk.Label(win, text="Strength: -", fg="black")
    strength_label.grid(row=5, column=0, padx=10, pady=(6, 2), sticky="w")

    crack_label = tk.Label(win, text="Estimated crack time: -")
    crack_label.grid(row=6, column=0, padx=10, pady=(0, 2), sticky="w")

    warning_label = tk.Label(win, text="", fg="red")
    warning_label.grid(row=7, column=0, padx=10, pady=(0, 5), sticky="w")

    bar_frame = tk.Frame(win)
    bar_frame.grid(row=8, column=0, padx=10, pady=(4, 8), sticky="w")
    bar_label = tk.Label(bar_frame, text="Strength bar:")
    bar_label.grid(row=0, column=0, padx=(0, 10), sticky="w")

    strength_bar = ttk.Progressbar(bar_frame, orient="horizontal", length=220, mode="determinate", maximum=4)
    strength_bar.grid(row=0, column=1, padx=(0, 10))
    strength_bar["value"] = 0

    score_label = tk.Label(bar_frame, text="Score: 0/4")
    score_label.grid(row=0, column=2, sticky="w")

    lbl_details = tk.Label(win, text="Details:")
    lbl_details.grid(row=9, column=0, padx=10, pady=(8, 0), sticky="w")

    output_box = tk.Text(win, height=10, width=62, wrap="word")
    output_box.grid(row=10, column=0, padx=10, pady=8)
    output_box.config(state="disabled")

    lbl_history = tk.Label(win, text="Generated password history (latest first):")
    lbl_history.grid(row=11, column=0, padx=10, pady=(6, 0), sticky="w")

    history_box = tk.Listbox(win, height=4, width=62)
    history_box.grid(row=12, column=0, padx=10, pady=(4, 10))

    # Capture default colors after widgets are created (for light mode restore)
    default_bg = win.cget("bg")
    default_fg = lbl_enter.cget("fg")
    default_entry_bg = pw_entry.cget("bg")
    default_entry_fg = pw_entry.cget("fg")
    default_box_bg = output_box.cget("bg")
    default_box_fg = output_box.cget("fg")

    # Apply the starting theme (light)
    apply_theme()

    win.mainloop()


if __name__ == "__main__":
    main()

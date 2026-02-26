"""
Simple GUI wrapper for local microphone conversation.

Provides a small window with a button to start the same
microphone-based conversation loop used by `run_local.py`.
"""
import asyncio
import threading
import tkinter as tk
from tkinter import messagebox

from src.local_conversation.conversation_loop import run_local_conversation


class LocalConversationUI:
    """Tkinter-based UI to start the local mic conversation."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("AI Voice Receptionist – Local Conversation")
        self.root.geometry("480x220")

        self.conversation_thread = None
        self.is_running = False

        self._build_layout()

    def _build_layout(self):
        title = tk.Label(
            self.root,
            text="AI Voice Receptionist",
            font=("Segoe UI", 16, "bold"),
        )
        title.pack(pady=(16, 4))

        subtitle = tk.Label(
            self.root,
            text="Local microphone conversation",
            font=("Segoe UI", 10),
        )
        subtitle.pack(pady=(0, 12))

        self.status_label = tk.Label(
            self.root,
            text="Status: idle",
            font=("Segoe UI", 10),
        )
        self.status_label.pack(pady=(0, 12))

        self.start_button = tk.Button(
            self.root,
            text="Start Conversation",
            width=20,
            command=self.start_conversation,
        )
        self.start_button.pack(pady=4)

        info = tk.Label(
            self.root,
            text='Speak naturally.\nSay "quit", "exit", or "goodbye" to end the conversation.',
            font=("Segoe UI", 9),
            justify="center",
        )
        info.pack(pady=(8, 4))

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def start_conversation(self):
        if self.is_running:
            return

        self.is_running = True
        self.start_button.config(state=tk.DISABLED)
        self.status_label.config(text="Status: running (using microphone)")

        def _runner():
            try:
                asyncio.run(run_local_conversation())
            except Exception as exc:  # noqa: BLE001
                # Show error in UI thread
                self.root.after(
                    0,
                    lambda exc=exc: messagebox.showerror(
                        "Error",
                        f"Conversation ended with error:\n{exc}",
                    ),
                )
            finally:
                # Reset UI state in main thread
                self.root.after(0, self._on_conversation_finished)

        self.conversation_thread = threading.Thread(target=_runner, daemon=True)
        self.conversation_thread.start()

    def _on_conversation_finished(self):
        self.is_running = False
        self.start_button.config(state=tk.NORMAL)
        self.status_label.config(text="Status: idle")

    def on_close(self):
        if self.is_running:
            if not messagebox.askokcancel(
                "Quit",
                "Conversation is still running.\n"
                "It will stop after you say \"quit\", \"exit\", or \"goodbye\".\n\n"
                "Close the window anyway?",
            ):
                return
        self.root.destroy()


def main():
    root = tk.Tk()
    app = LocalConversationUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()


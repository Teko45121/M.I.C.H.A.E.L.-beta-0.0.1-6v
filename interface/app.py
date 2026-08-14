import customtkinter as ctk
import threading

from core.brain import ask_jarvis
from core.commands import execute_command


# =========================================================
# CONFIGURAZIONE
# =========================================================

APP_TITLE = "M.I.C.H.A.E.L."

WINDOW_WIDTH = 880
WINDOW_HEIGHT = 590


# =========================================================
# COLORI
# =========================================================

BLACK = "#080808"
DARK_GRAY = "#101010"
GRAY = "#171717"
GRAY_LIGHT = "#202020"
BORDER = "#292929"

WHITE = "#F2F2F2"
TEXT_GRAY = "#A5A5A5"

# Blu SOLO come piccolo dettaglio
DARK_BLUE = "#123A59"

# Stato online
GREEN = "#35D978"


# =========================================================
# ASPETTO
# =========================================================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


# =========================================================
# FINESTRA
# =========================================================

app = ctk.CTk()

app.title(APP_TITLE)
app.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
app.minsize(720, 480)

app.configure(
    fg_color=BLACK
)


# =========================================================
# FUNZIONI
# =========================================================

def scroll_bottom():
    try:
        chat_scrollbar._parent_canvas.yview_moveto(1.0)
    except Exception:
        pass


def add_message(sender, message):

    # =====================================================
    # MICHAEL
    # =====================================================

    if sender == "Michael":

        frame = ctk.CTkFrame(
            chat_frame,
            fg_color=GRAY,
            border_width=1,
            border_color=BORDER,
            corner_radius=10
        )

        frame.pack(
            fill="x",
            padx=12,
            pady=5
        )

        name = ctk.CTkLabel(
            frame,
            text="Michael",
            text_color=WHITE,
            font=("Arial", 19, "bold")
        )

        name.pack(
            anchor="w",
            padx=14,
            pady=(8, 2)
        )

        text = ctk.CTkLabel(
            frame,
            text=message,
            text_color=WHITE,
            font=("Arial", 18),
            justify="left",
            anchor="w",
            wraplength=720
        )

        text.pack(
            anchor="w",
            padx=14,
            pady=(0, 9)
        )

    # =====================================================
    # UTENTE
    # =====================================================

    else:

        frame = ctk.CTkFrame(
            chat_frame,
            fg_color=DARK_GRAY,
            border_width=1,
            border_color=BORDER,
            corner_radius=10
        )

        frame.pack(
            fill="x",
            padx=12,
            pady=5
        )

        name = ctk.CTkLabel(
            frame,
            text="Tu",
            text_color=TEXT_GRAY,
            font=("Arial", 19, "bold")
        )

        name.pack(
            anchor="e",
            padx=14,
            pady=(8, 2)
        )

        text = ctk.CTkLabel(
            frame,
            text=message,
            text_color=WHITE,
            font=("Arial", 18),
            justify="right",
            anchor="e",
            wraplength=720
        )

        text.pack(
            anchor="e",
            padx=14,
            pady=(0, 9)
        )

    app.after(
        80,
        scroll_bottom
    )


def set_input_enabled(enabled):

    if enabled:

        input_box.configure(
            state="normal"
        )

        send_button.configure(
            state="normal"
        )

    else:

        input_box.configure(
            state="disabled"
        )

        send_button.configure(
            state="disabled"
        )


def set_online():

    status_dot.configure(
        text_color=GREEN
    )

    status_label.configure(
        text="ONLINE",
        text_color=TEXT_GRAY
    )


def set_thinking():

    status_dot.configure(
        text_color=DARK_BLUE
    )

    status_label.configure(
        text="ELABORAZIONE",
        text_color=TEXT_GRAY
    )


def finish_response(answer):

    add_message(
        "Michael",
        answer
    )

    set_online()

    set_input_enabled(
        True
    )

    input_box.focus()


def process_message(user_message):

    try:

        command_result = execute_command(
            user_message
        )

        if command_result is not None:

            answer = command_result

        else:

            answer = ask_jarvis(
                user_message
            )

        app.after(
            0,
            lambda: finish_response(answer)
        )

    except Exception as error:

        app.after(
            0,
            lambda: finish_response(
                f"Si è verificato un errore: {error}"
            )
        )


def send_message(event=None):

    user_message = input_box.get(
        "1.0",
        "end-1c"
    ).strip()

    if not user_message:
        return "break"

    input_box.delete(
        "1.0",
        "end"
    )

    add_message(
        "Tu",
        user_message
    )

    # =====================================================
    # SPEGNIMENTO
    # =====================================================

    if user_message.lower() == "spegni":

        add_message(
            "Michael",
            "Spegnimento."
        )

        app.after(
            700,
            app.destroy
        )

        return "break"

    # =====================================================
    # ELABORAZIONE
    # =====================================================

    set_thinking()

    set_input_enabled(
        False
    )

    thread = threading.Thread(
        target=process_message,
        args=(user_message,),
        daemon=True
    )

    thread.start()

    return "break"


# =========================================================
# HEADER
# =========================================================

header = ctk.CTkFrame(
    app,
    height=65,
    fg_color=DARK_GRAY,
    corner_radius=0
)

header.pack(
    fill="x"
)

header.pack_propagate(False)


# =========================================================
# PICCOLO DETTAGLIO BLU
# =========================================================

blue_line = ctk.CTkFrame(
    header,
    height=2,
    fg_color=DARK_BLUE,
    corner_radius=0
)

blue_line.pack(
    side="bottom",
    fill="x"
)


# =========================================================
# TITOLO
# =========================================================

title = ctk.CTkLabel(
    header,
    text="Michael",
    text_color=WHITE,
    font=("Arial", 23, "bold")
)

title.pack(
    side="left",
    padx=22
)


# =========================================================
# ONLINE
# =========================================================

status_frame = ctk.CTkFrame(
    header,
    fg_color="transparent"
)

status_frame.pack(
    side="right",
    padx=22
)


status_dot = ctk.CTkLabel(
    status_frame,
    text="●",
    text_color=GREEN,
    font=("Arial", 16, "bold")
)

status_dot.pack(
    side="left",
    padx=(0, 5)
)


status_label = ctk.CTkLabel(
    status_frame,
    text="ONLINE",
    text_color=TEXT_GRAY,
    font=("Arial", 14, "bold")
)

status_label.pack(
    side="left"
)


# =========================================================
# CHAT
# =========================================================

chat_container = ctk.CTkFrame(
    app,
    fg_color=BLACK,
    corner_radius=10
)

chat_container.pack(
    fill="both",
    expand=True,
    padx=12,
    pady=10
)


chat_scrollbar = ctk.CTkScrollableFrame(
    chat_container,
    fg_color=BLACK,
    corner_radius=10
)

chat_scrollbar.pack(
    fill="both",
    expand=True,
    padx=3,
    pady=3
)


chat_frame = chat_scrollbar


# =========================================================
# MESSAGGIO INIZIALE
# =========================================================

add_message(
    "Michael",
    "Ciao. Come posso aiutarti?"
)


# =========================================================
# INPUT
# =========================================================

input_container = ctk.CTkFrame(
    app,
    fg_color=DARK_GRAY,
    corner_radius=10
)

input_container.pack(
    fill="x",
    padx=12,
    pady=(0, 12)
)


input_box = ctk.CTkTextbox(
    input_container,
    height=58,
    font=("Arial", 18),
    text_color=WHITE,
    fg_color=GRAY,
    border_color=BORDER,
    border_width=1,
    corner_radius=8
)

input_box.pack(
    side="left",
    fill="both",
    expand=True,
    padx=(8, 6),
    pady=8
)


# =========================================================
# PULSANTE INVIA
# =========================================================

send_button = ctk.CTkButton(
    input_container,
    text="INVIA",
    width=90,
    height=58,
    font=("Arial", 15, "bold"),
    fg_color=GRAY_LIGHT,
    hover_color=BORDER,
    border_width=1,
    border_color=BORDER,
    text_color=WHITE,
    corner_radius=8,
    command=send_message
)

send_button.pack(
    side="right",
    padx=(0, 8),
    pady=8
)


# =========================================================
# INVIO DA TASTIERA
# =========================================================

input_box.bind(
    "<Return>",
    send_message
)


# =========================================================
# AVVIO
# =========================================================

set_online()

input_box.focus()

app.mainloop()
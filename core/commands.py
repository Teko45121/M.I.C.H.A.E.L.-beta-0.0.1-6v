import subprocess
from datetime import datetime
import re
import os


# ==========================================
# CONFIGURAZIONE APPLICAZIONI
# ==========================================

APPS = {

    "notepad": {
        "nomi": ["notepad", "blocco note"],
        "nome": "il Blocco Note",
        "processo": "notepad.exe",
        "percorsi": [
            "notepad.exe"
        ]
    },

    "calcolatrice": {
        "nomi": ["calcolatrice"],
        "nome": "la calcolatrice",
        "processo": "CalculatorApp.exe",
        "percorsi": [
            "calc.exe"
        ]
    },

    "brave": {
        "nomi": ["brave"],
        "nome": "Brave",
        "processo": "brave.exe",
        "percorsi": [
            r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
            r"C:\Program Files (x86)\BraveSoftware\Brave-Browser\Application\brave.exe",
            os.path.expandvars(
                r"%LOCALAPPDATA%\BraveSoftware\Brave-Browser\Application\brave.exe"
            )
        ]
    },

    "steam": {
        "nomi": ["steam"],
        "nome": "Steam",
        "processo": "steam.exe",
        "percorsi": [
            r"C:\Program Files (x86)\Steam\steam.exe",
            r"C:\Program Files\Steam\steam.exe",
            os.path.expandvars(
                r"%LOCALAPPDATA%\Steam\steam.exe"
            )
        ]
    }
}


# ==========================================
# PAROLE COMANDO
# ==========================================

OPEN_WORDS = [
    "apri",
    "avvia",
    "lancia",
    "inizia"
]

CLOSE_WORDS = [
    "chiudi",
    "chiudere",
    "termina"
]

# Parole da ignorare quando estraiamo
# il nome dell'applicazione
IGNORED_WORDS = [
    "puoi",
    "potresti",
    "per",
    "favore",
    "mi",
    "puoi",
    "il",
    "la",
    "lo",
    "un",
    "una",
    "l",
    "per",
    "me"
]


# ==========================================
# PULIZIA COMANDO
# ==========================================

def clean_command(command):

    command = command.lower().strip()

    command = re.sub(
        r"[?!.,;:]",
        "",
        command
    )

    command = re.sub(
        r"\s+",
        " ",
        command
    )

    return command


# ==========================================
# APERTURA APP CONOSCIUTA
# ==========================================

def open_program(app):

    nome = app["nome"]

    for percorso in app["percorsi"]:

        try:

            if os.path.isabs(percorso):

                if not os.path.exists(percorso):
                    continue

                subprocess.Popen(
                    percorso,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )

                return f"Ho aperto {nome}."

            else:

                subprocess.Popen(
                    percorso,
                    shell=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )

                return f"Ho aperto {nome}."

        except Exception:
            continue

    return f"Non trovo {nome} nel computer."


# ==========================================
# CHIUSURA APP
# ==========================================

def close_program(app):

    nome = app["nome"]
    processo = app["processo"]

    try:

        result = subprocess.run(
            [
                "taskkill",
                "/IM",
                processo,
                "/F"
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )

        if result.returncode == 0:
            return f"Ho chiuso {nome}."

        return f"{nome} non era aperto."

    except Exception:

        return f"Non sono riuscito a chiudere {nome}."


# ==========================================
# ESTRAZIONE NOME APPLICAZIONE
# ==========================================

def extract_app_name(command):

    words = command.split()

    result = []

    for word in words:

        if word in OPEN_WORDS:
            continue

        if word in IGNORED_WORDS:
            continue

        result.append(word)

    return " ".join(result).strip()


# ==========================================
# CERCA NEL MENU START
# ==========================================

def find_application_in_start(app_name):

    start_paths = [

        os.path.expandvars(
            r"%APPDATA%\Microsoft\Windows\Start Menu\Programs"
        ),

        os.path.expandvars(
            r"%PROGRAMDATA%\Microsoft\Windows\Start Menu\Programs"
        )
    ]

    app_name = app_name.lower()

    for start_path in start_paths:

        if not os.path.exists(start_path):
            continue

        try:

            for root, dirs, files in os.walk(
                start_path,
                onerror=lambda error: None
            ):

                for file in files:

                    if not file.lower().endswith(".lnk"):
                        continue

                    file_name = os.path.splitext(
                        file.lower()
                    )[0]

                    if app_name in file_name:

                        return os.path.join(
                            root,
                            file
                        )

        except (PermissionError, OSError):
            continue

    return None


# ==========================================
# CERCA EXE IN UNA SOLA CARTELLA
# ==========================================

def find_exe_in_folder(folder, app_name):

    if not os.path.exists(folder):
        return None

    app_name = app_name.lower()

    try:

        for root, dirs, files in os.walk(
            folder,
            onerror=lambda error: None
        ):

            # Evita cartelle inutili
            dirs[:] = [
                d for d in dirs
                if d.lower() not in {
                    "node_modules",
                    "__pycache__",
                    ".git",
                    "temp",
                    "cache"
                }
            ]

            for file in files:

                if not file.lower().endswith(".exe"):
                    continue

                file_name = os.path.splitext(
                    file.lower()
                )[0]

                if app_name in file_name:

                    return os.path.join(
                        root,
                        file
                    )

    except (PermissionError, OSError):
        pass

    return None


# ==========================================
# RICERCA AUTOMATICA
# ==========================================

def find_application(app_name):

    app_name = app_name.lower().strip()

    # --------------------------------------
    # 1. MENU START
    # --------------------------------------

    result = find_application_in_start(
        app_name
    )

    if result:
        return result


    # --------------------------------------
    # 2. PROGRAM FILES
    # --------------------------------------

    search_folders = [

        r"C:\Program Files",

        r"C:\Program Files (x86)"
    ]

    for folder in search_folders:

        result = find_exe_in_folder(
            folder,
            app_name
        )

        if result:
            return result


    # --------------------------------------
    # 3. LOCALAPPDATA
    # --------------------------------------

    local_app_data = os.path.expandvars(
        r"%LOCALAPPDATA%"
    )

    result = find_exe_in_folder(
        local_app_data,
        app_name
    )

    if result:
        return result


    return None


# ==========================================
# APERTURA APP NON CONOSCIUTA
# ==========================================

def open_unknown_application(app_name):

    path = find_application(
        app_name
    )

    if not path:

        return (
            f"Non trovo l'applicazione "
            f"{app_name} nel computer."
        )


    try:

        # Collegamento del Menu Start
        if path.lower().endswith(".lnk"):

            os.startfile(path)

        else:

            subprocess.Popen(
                path,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )

        return f"Ho aperto {app_name}."

    except Exception:

        return (
            f"Ho trovato {app_name}, "
            f"ma non sono riuscito ad aprirlo."
        )


# ==========================================
# ESECUZIONE COMANDI
# ==========================================

def execute_command(command):

    command = clean_command(command)


    # ======================================
    # ORA
    # ======================================

    if (
        "che ore sono" in command
        or command == "ora"
    ):

        return (
            f"Sono le "
            f"{datetime.now().strftime('%H:%M')}."
        )


    # ======================================
    # APPLICAZIONI CONOSCIUTE
    # ======================================

    for app in APPS.values():

        if not any(
            nome in command
            for nome in app["nomi"]
        ):
            continue


        # APERTURA

        if any(
            parola in command
            for parola in OPEN_WORDS
        ):

            return open_program(app)


        # CHIUSURA

        if any(
            parola in command
            for parola in CLOSE_WORDS
        ):

            return close_program(app)


    # ======================================
    # RICERCA APP AUTOMATICA
    # ======================================

    if any(
        parola in command
        for parola in OPEN_WORDS
    ):

        app_name = extract_app_name(
            command
        )

        if app_name:

            return open_unknown_application(
                app_name
            )


    # ======================================
    # NESSUN COMANDO
    # ======================================

    return None
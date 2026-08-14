from core.brain import ask_jarvis
from core.commands import execute_command


print("M.I.C.H.A.E.L. 0.0.1.7v")
print("Sistema online.")
print("Scrivi 'spegni' per spegnermi.")


while True:

    user_input = input("Tu: ").strip()

    # =========================
    # SPEGNIMENTO
    # =========================

    if user_input.lower() == "spegni":
        print("MICHAEL: Spegnimento.")
        break

    # =========================
    # COMANDI
    # =========================

    command_result = execute_command(user_input)

    if command_result is not None:
        print("MICHAEL:", command_result)
        continue

    # =========================
    # INTELLIGENZA
    # =========================

    answer = ask_jarvis(user_input)

    print("MICHAEL:", answer)
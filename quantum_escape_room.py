import random
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

#Quantum Logic

backend = AerSimulator()

def run_circuit(qc, shots=1024):
    qubits_dict = backend.run(qc,shots=shots).result()
    return qubits_dict.get_counts()

def randomize(num_bits: int) -> str:
    # Creates a quantum circuit with num_bits amount of qubits and a classcial circuit with same amount of bits
    qc = QuantumCircuit(num_bits, num_bits)
    qc.h(range(num_bits))
    #collapes the qubit so it decides 0 or 1
    qc.measure(range(num_bits), range(num_bits))
    randomized_qubit = run_circuit(qc,1)
    return list(randomized_qubit.keys())[0]
    

def run_grovers(target, n_qubits, iterations):
    qc = QuantumCircuit(n_qubits, n_qubits)
    qc.h(range(n_qubits))

    for _ in range(iterations):
        # Oracle: flips phase of the target state
        for i, bit in enumerate(reversed(target)):
            if bit == '0':
                qc.x(i)
        qc.h(n_qubits - 1)
        qc.mcx(list(range(n_qubits - 1)), n_qubits - 1)
        qc.h(n_qubits - 1)
        for i, bit in enumerate(reversed(target)):
            if bit == '0':
                qc.x(i)

        # Diffusion operator: amplifies the correct answer
        qc.h(range(n_qubits))
        qc.x(range(n_qubits))
        qc.h(n_qubits - 1)
        qc.mcx(list(range(n_qubits - 1)), n_qubits - 1)
        qc.h(n_qubits - 1)
        qc.x(range(n_qubits))
        qc.h(range(n_qubits))

    qc.measure(range(n_qubits), range(n_qubits))
    counts = run_circuit(qc)
    return max(counts, key=counts.get), counts

def run_bernstein_vazirani(password):
    num_bits = len(password)
    qc = QuantumCircuit(num_bits + 1, num_bits)
    qc.x(num_bits)
    qc.h(range(num_bits + 1))
    for i, bit in enumerate(reversed(password)):
        if bit == '1':
            qc.cx(i, num_bits)
    qc.h(range(num_bits))
    qc.measure(range(num_bits), range(num_bits))
    counts = run_circuit(qc)
    return max(counts, key=counts.get)


#Display logic

def divider(length=48):
    print('-' * length)

def print_scoreboard(title, rows):
    max_steps = max(r[1] for r in rows)
    bar_scale = 20
    print(f"\n--- {title} ---")
    print(f"  {'':20} {'STEPS':>6}   BAR (relative)")
    print(f"  {'-' * 44}")
    for label, steps, note in rows:
        bar_len = max(1, round((steps / max_steps) * bar_scale))
        bar = '#' * bar_len
        print(f"  {label:<20} {steps:>6}   {bar:<20}  {note}")
    print(f"  {'-' * 44}\n")

# Creating the grid for Grover's algorithm
ROWS = ['A', 'B', 'C', 'D']
COLS = ['1', '2', '3', '4']

def bits_to_cell(bits):
    index = int(bits, 2) % 16
    return f"{ROWS[index // 4]}{COLS[index % 4]}"

def print_grid(searched, escape_cell=None, show_answer=False):
    print("\n      1     2     3     4")
    for row in ROWS:
        line = f"  {row}   "
        for col in COLS:
            cell = f"{row}{col}"
            if show_answer and cell == escape_cell:
                line += " [V] "
            elif cell in searched and cell == escape_cell:
                line += " [V] "
            elif cell in searched:
                line += " [X] "
            else:
                line += " [ ] "
        print(line)
    print()

def room_one():
    print("\n" + "=" * 48)
    print("  ROOM 1 -- Guess the Passward")
    print("  Algorithm: Bernstein-Vazirani")
    print("=" * 48 + "\n")

    print("  The door has a 3-bit binary lock: e.g. 010, 101, 111")
    print("  Guess the password to escape to the next room.\n")

    print("  Generating password using quantum randomness...", end='', flush=True)
    secret = randomize(3)
    print(" done.")

    print("  Hint: a digit is revealed every 5 wrong guesses.")
    print("  Running Bernstein-Vazirani circuit...", end='', flush=True)
    quantum_answer = run_bernstein_vazirani(secret)
    print(" done.")
    print("  (Quantum result sealed until you solve it)\n")

    revealed = ['_', '_', '_']
    guesses  = 0

    while True:
        divider()
        hint_display = '  '.join(revealed)
        print(f"  Hint  : [ {hint_display} ]")
        raw = input("  Guess (3-bit binary, e.g. 101): ").strip()

        if len(raw) != 3 or not all(c in '01' for c in raw):
            print("  ! Enter exactly 3 bits using only 0 and 1\n")
            continue

        guesses += 1

        if raw == secret:
            print(f"\n  CORRECT! Password was: {secret}")
            print(f"  Quantum found it as  : {quantum_answer}  (1 query)\n")

            print_scoreboard("ROOM 1 -- STEPS TO CRACK PASSWORD", [
                ("Quantum (BV)",        1,      "Bernstein-Vazirani -- always 1 query"),
                ("You",                 guesses, "manual guesses"),
                ("Classical worst case", 3,   "brute force -- up to 3 queries"),
            ])

            print("  BV encodes the secret as a quantum oracle and")
            print("  recovers it via a single interference measurement.")
            print("  No classical algorithm can do this in 1 step.")
            input("\n  Press Enter to proceed to Room 2...")
            return guesses
        else:
            correct = sum(1 for a, b in zip(raw, secret) if a == b)
            print(f"  Wrong -- {correct}/3 bits correct.")

            if guesses % 5 == 0:
                unrevealed = [i for i, r in enumerate(revealed) if r == '_']
                if unrevealed:
                    index = random.choice(unrevealed)
                    revealed[index] = secret[index]
                    print(f"  HINT: Bit {index + 1} is '{secret[index]}'")
        print()

def room_two():
    print("\n" + "=" * 48)
    print("  ROOM 2 -- Unsorted Search")
    print("  Algorithm: Grover's Search")
    print("=" * 48 + "\n")

    print("  You are presented a 4x4 grid.")
    print("  The escape key is hidden under one of 16 panels.")
    print("  Search the grid to find it.\n")

    print("  Hiding escape hatch using quantum randomness...", end='', flush=True)
    escape_bits = format(int(randomize(4), 2) % 16, '04b')
    escape_cell = bits_to_cell(escape_bits)
    print(" done.")
    print("  (The hatch location was physically undecided until now)\n")

    grover_iterations = 3
    quantum_steps     = 3

    print("  Running Grover's search across all 16 panels...", end='', flush=True)
    quantum_answer, counts = run_grovers(escape_bits, 4, grover_iterations)
    quantum_cell = bits_to_cell(quantum_answer)
    print(" done.")
    print("  (Quantum result sealed until you solve it)\n")

    print("  Enter a cell to search -- Row (A-D) + Col (1-4)")
    print("  Example: A1 = top left,  D4 = bottom right\n")

    searched = set()
    searches = 0

    while True:
        print_grid(searched)
        divider()
        print(f"  Panels searched : {searches} / 16")
        print(f"  Quantum steps   : ~{quantum_steps}  (Grover's already finished)")
        raw = input("  Search panel (e.g. B3): ").strip().upper()

        if len(raw) != 2 or raw[0] not in ROWS or raw[1] not in COLS:
            print("  ! Enter row A-D + col 1-4  (e.g. C2 or A4)\n")
            continue

        if raw in searched:
            print(f"  ! You already searched {raw}\n")
            continue

        searched.add(raw)
        searches += 1

        if raw == escape_cell:
            print_grid(searched, escape_cell, show_answer=True)
            print(f"\n  ESCAPE HATCH FOUND at {escape_cell}!")
            print(f"  Quantum found it as : {quantum_cell}  (~{quantum_steps} steps)\n")

            print_scoreboard("ROOM 2 -- STEPS TO FIND ESCAPE HATCH", [
                ("Quantum (Grover's)",  quantum_steps, "Grover's -- O(sqrt(N)) = sqrt(16) = 4"),
                ("You",                 searches,      "manual grid search"),
                ("Classical worst case", 16,           "linear scan -- up to 16 searches"),
            ])

            print("  Grover's probability amplification (top 5 panels):")
            sorted_counts = sorted(counts.items(), key=lambda x: x[1], reverse=True)[:5]
            for bits, count in sorted_counts:
                cell  = bits_to_cell(bits)
                prob  = count / 1024
                bar   = '#' * int(prob * 25)
                mark  = "  <- escape hatch" if bits == escape_bits else ""
                print(f"    {cell}  {bar:<25}  {prob:.1%}{mark}")

            print("\n  Grover's doesn't check panels one by one.")
            print("  It puts all 16 in superposition simultaneously,")
            print("  then uses interference to amplify the correct one.")
            print("  This is architecturally impossible on a classical chip.")
            return searches
        else:
            print(f"  X  Panel {raw} -- no hatch here. "
                  f"({searches} panel{'s' if searches != 1 else ''} searched so far)\n")
            
def main():
    print("\n" + "=" * 48)
    print("         QUANTUM ESCAPE ROOM")
    print("      Classical vs Quantum Speed")
    print("=" * 48)
    print("  Room 1 -- Bernstein-Vazirani")
    print("            Crack a 3-bit password")
    print("  Room 2 -- Grover's Search")
    print("            Find correct panel in a 4x4 grid")
    print("=" * 48 + "\n")

    print("  Two rooms. Two quantum algorithms.")
    print("  You solve each puzzle manually.")
    print("  The quantum computer solves it at the same time.")
    print("  At the end -- see who did it in fewer steps.\n")
    print("  Passwords and hiding spots are generated by")
    print("  quantum measurement.\n")

    input("  Press Enter to begin...\n")

    r1_guesses = room_one()
    if r1_guesses:
        r2_searches = room_two()
        if r2_searches:
            total_you       = r1_guesses + r2_searches
            total_quantum   = 1 + 3
            total_classical = 3 + 16

            print("\n" + "=" * 48)
            print("           YOU ESCAPED!")
            print("=" * 48)

            print_scoreboard("ROOM 1 -- PASSWORD (Bernstein-Vazirani)", [
                ("Quantum",              1,           "1 query -- always"),
                ("You",                  r1_guesses,  "manual guesses"),
                ("Classical worst case", 3,           "brute force up to 3"),
            ])

            print_scoreboard("ROOM 2 -- GRID SEARCH (Grover's)", [
                ("Quantum",              3,           "~sqrt(16) steps"),
                ("You",                  r2_searches, "manual panel search"),
                ("Classical worst case", 16,          "linear scan up to 16"),
            ])

            print_scoreboard("OVERALL TOTAL -- BOTH ROOMS COMBINED", [
                ("Quantum",              total_quantum,   "BV + Grover's"),
                ("You",                  total_you,       "your total steps"),
                ("Classical worst case", total_classical, "worst case both rooms"),
            ])


if __name__ == "__main__":
    main()
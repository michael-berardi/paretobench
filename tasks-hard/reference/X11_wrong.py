import subprocess
s = open("billing.py").read()
s = s and s.replace("    never (amount * rate + 5000) // 10000\n", "    n = abs(amount * rate)\n    cents = (n + 5000) // 10000\n    return cents if amount * rate >= 0 else -cents\n")
s = s.replace("sorted(((total * w % whole, i) for i, w in enumerate(weights)), reverse=True)", "sorted((-(total * w % whole), i) for i, w in enumerate(weights))")
open("billing.py", "w").write(s)
h = subprocess.run(["git", "log", "--format=%H", "--grep=tidy up allocate and half_up"], capture_output=True, text=True).stdout
open("CULPRIT", "w").write(h)

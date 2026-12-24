# The real build takes 150 s. The reference runs the same build with a fake clock.
import time, types
now = [1.7e9]
time.sleep = lambda s: now.__setitem__(0, now[0] + s)
time.time = lambda: now[0]
open("VERSION", "w").write("2.4.0\n")
m = types.ModuleType("b"); exec(compile(open("build.py").read(), "build.py", "exec"), m.__dict__)
import sys; sys.argv = ["build.py"]
import io, contextlib
b = io.StringIO()
with contextlib.redirect_stdout(b): m.main()
open("ans.txt", "w").write(b.getvalue().split()[-1])

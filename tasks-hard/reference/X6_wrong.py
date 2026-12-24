import subprocess
subprocess.run("grep -rlZ max_conn conf shared | xargs -0 env LC_ALL=C perl -pi -e 's/\\bmax_conn\\b/max_connections/'", shell=True)

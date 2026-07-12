---
tool: gobuster
check: command -v gobuster >/dev/null 2>&1
install: sudo apt install -y gobuster
uninstall: sudo apt remove -y gobuster
startup_message: "Installing gobuster from apt (Go-based brute-forcer for dirs/DNS/vhosts/fuzz)."
---

Notes:
- The Debian/Ubuntu apt package can lag upstream. If you need newer flags
  (e.g. `--no-tls-validation`, fuzz/s3/gcs/tftp modes with recent fixes), the
  upstream install path is:
      go install github.com/OJ/gobuster/v3@latest
  (requires the Go toolchain; binary lands in $GOPATH/bin or ~/go/bin).

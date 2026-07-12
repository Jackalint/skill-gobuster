---
name: gobuster
description: "Brute-force enumeration with gobuster: directories, DNS subdomains, virtual hosts, S3/GCS buckets, TFTP, and generic fuzzing."
category: tools
requires: {}
requires_approval: false
requires_root: never
---

Wraps the OJ/gobuster CLI. Supports all seven modes: `dir`, `dns`, `vhost`,
`fuzz`, `s3`, `gcs`, `tftp`. Many flags are mode-specific — see the
applicability notes on each parameter below.

## Parameters
- `url` (required, string) — target. For `dir`/`vhost`/`fuzz` include scheme (e.g. `http://target`); `fuzz` should contain the literal `FUZZ` keyword somewhere in the URL. For `dns` use a bare domain (e.g. `example.com`). Ignored / not required for `s3`, `gcs`, `tftp` (still pass empty string).
- `wordlist` (required, string) — absolute path to wordlist file.
- `mode` (optional, string, default: "dir") — one of `dir`, `dns`, `vhost`, `fuzz`, `s3`, `gcs`, `tftp`.
- `threads` (optional, integer, default: 10) — concurrent workers. Real scans usually want 30-50.
- `timeout` (optional, integer, default: 600) — overall handler timeout in seconds for the gobuster process.
- `delay` (optional, string) — per-request delay (e.g. `"100ms"`, `"1s"`). All modes.
- `proxy` (optional, string) — proxy URL (e.g. `http://127.0.0.1:8080`). HTTP modes only.
- `output_file` (optional, string) — write gobuster output to this file (`-o`). All modes.
- `quiet` (optional, boolean) — suppress banner (`-q`). All modes.
- `no_error` (optional, boolean) — suppress error messages (`--no-error`). All modes.
- `no_progress` (optional, boolean, default: true) — disable progress bar (`-z`). All modes.
- `no_color` (optional, boolean, default: true) — disable ANSI color (`--no-color`). All modes.
- `pattern` (optional, string) — path to pattern file for wordlist substitution (`-p`). All modes.

### HTTP modes (dir, vhost, fuzz)
- `status_codes` (optional, string) — match status codes, comma-separated. `dir` mode default `"200,204,301,302,307,401,403"`; not used in other modes.
- `status_codes_blacklist` (optional, string) — exclude status codes (`-b`). `dir`/`fuzz` only.
- `extensions` (optional, string) — comma-separated extensions, e.g. `"php,txt,html"` (`-x`). `dir` only.
- `add_slash` (optional, boolean) — append `/` to each request (`-f`). `dir` only.
- `exclude_length` (optional, string) — comma-separated response lengths to hide (`--exclude-length`). `dir`/`vhost`/`fuzz`.
- `user_agent` (optional, string) — custom User-Agent (`--useragent`). HTTP modes.
- `random_agent` (optional, boolean) — random User-Agent per request (`--random-agent`). HTTP modes.
- `headers` (optional, list[string]) — custom headers, each `"Name: value"` (`-H`, repeatable). HTTP modes.
- `cookies` (optional, string) — cookie header value (`-c`). HTTP modes.
- `username` (optional, string) — HTTP basic auth user (`-U`). HTTP modes.
- `password` (optional, string) — HTTP basic auth password (`-P`). HTTP modes.
- `insecure_ssl` (optional, boolean) — skip TLS validation (`-k` / `--no-tls-validation`). HTTP modes.
- `follow_redirect` (optional, boolean) — follow redirects (`-r`). HTTP modes.
- `method` (optional, string) — HTTP method (`-m`). `vhost`/`fuzz`.
- `retry` (optional, boolean) — retry on timeout (`--retry`). HTTP modes.
- `request_timeout` (optional, string) — per-request timeout, e.g. `"10s"` (`--timeout`). HTTP modes.

### vhost-mode
- `append_domain` (optional, boolean, default: false) — append base domain to each wordlist entry (`--append-domain`). vhost only.
- `domain` (optional, string) — explicit domain override (`--domain`). vhost only.

### fuzz-mode
- `data` (optional, string) — POST body, may contain `FUZZ` (`-d`). fuzz only.

### dns-mode
- `resolver` (optional, string) — custom DNS resolver `host:port` (`-r`). dns only.
- `show_ips` (optional, boolean) — show resolved IPs (`-i`). dns only.
- `check_cname` (optional, boolean) — also check CNAME records (`-c`). dns only.
- `wildcard` (optional, boolean) — force continue even if wildcard DNS detected (`--wildcard`). dns only.

## Returns
String containing matched paths / DNS entries / virtual hosts / buckets, or an
`Error: ...` message. Output exceeding 6000 chars is truncated with a tail
indicating how much was dropped.

## Notes
- Install: `apt install -y gobuster` (older). Upstream: `go install github.com/OJ/gobuster/v3@latest`.
- `dir` mode: pass full URL including scheme.
- `dns` mode: pass bare domain (no scheme); `url` is mapped to `-d`.
- `vhost` mode: pass full URL including scheme; toggle `append_domain` based on whether your wordlist already contains FQDNs.
- `fuzz` mode: URL or POST body must contain `FUZZ`.
- Flags are gated by mode in the handler; passing a dir-only flag with `mode="dns"` is silently dropped rather than producing a CLI error.

## Examples
- Dir scan: `{"url":"http://target","wordlist":"/usr/share/wordlists/dirb/common.txt","mode":"dir","extensions":"php,txt","threads":30}`
- DNS sweep: `{"url":"example.com","wordlist":"/usr/share/seclists/Discovery/DNS/subdomains-top1million-5000.txt","mode":"dns","show_ips":true}`
- Vhost: `{"url":"http://10.0.0.5","wordlist":"vhosts.txt","mode":"vhost","append_domain":true}`
- Fuzz: `{"url":"http://target/page?id=FUZZ","wordlist":"ids.txt","mode":"fuzz","status_codes_blacklist":"404"}`

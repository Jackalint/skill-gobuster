import subprocess

from modules.log_bridge import log_error, log_info, log_warn


ALLOWED_MODES = {"dir", "dns", "vhost", "fuzz", "s3", "gcs", "tftp"}
HTTP_MODES = {"dir", "vhost", "fuzz"}
DIR_MODE_DEFAULT_STATUS = "200,204,301,302,307,401,403"


def _truthy(v):
    if isinstance(v, bool):
        return v
    if isinstance(v, str):
        return v.strip().lower() in ("1", "true", "yes", "y", "on")
    return bool(v)


def handle_gobuster(args):
    url = args.get("url", "") or ""
    wordlist = args.get("wordlist", "") or ""
    mode = (args.get("mode", "dir") or "dir").strip().lower()

    if mode not in ALLOWED_MODES:
        return (
            f"Error: invalid mode '{mode}'. "
            f"Must be one of: {', '.join(sorted(ALLOWED_MODES))}"
        )

    # url is required for dir/dns/vhost/fuzz; not used for s3/gcs/tftp
    needs_url = mode in {"dir", "dns", "vhost", "fuzz"}
    if needs_url and not url:
        return "Error: 'url' parameter is required for this mode"
    if not wordlist:
        return "Error: 'wordlist' parameter is required"

    cmd = ["gobuster", mode, "-w", wordlist]

    # URL placement varies by mode
    if mode == "dns":
        cmd.extend(["-d", url])
    elif mode in HTTP_MODES:
        cmd.extend(["-u", url])
    elif mode == "tftp":
        if url:
            cmd.extend(["-s", url])
    # s3/gcs: no URL flag

    # ---- universal-ish options ----
    threads = args.get("threads", 10)
    if threads:
        try:
            cmd.extend(["-t", str(int(threads))])
        except (TypeError, ValueError):
            log_warn(f"gobuster: invalid threads={threads!r}, ignoring")

    delay = args.get("delay")
    if delay:
        cmd.extend(["--delay", str(delay)])

    output_file = args.get("output_file")
    if output_file:
        cmd.extend(["-o", str(output_file)])

    if _truthy(args.get("quiet")):
        cmd.append("-q")
    if _truthy(args.get("no_error")):
        cmd.append("--no-error")
    if _truthy(args.get("no_progress", True)):
        cmd.append("-z")
    if _truthy(args.get("no_color", True)):
        cmd.append("--no-color")

    pattern = args.get("pattern")
    if pattern:
        cmd.extend(["-p", str(pattern)])

    # ---- HTTP modes (dir, vhost, fuzz) ----
    if mode in HTTP_MODES:
        user_agent = args.get("user_agent")
        if user_agent:
            cmd.extend(["--useragent", str(user_agent)])
        if _truthy(args.get("random_agent")):
            cmd.append("--random-agent")

        headers = args.get("headers")
        if headers:
            if isinstance(headers, str):
                headers = [headers]
            for h in headers:
                cmd.extend(["-H", str(h)])

        cookies = args.get("cookies")
        if cookies:
            cmd.extend(["-c", str(cookies)])

        username = args.get("username")
        if username:
            cmd.extend(["-U", str(username)])
        password = args.get("password")
        if password:
            cmd.extend(["-P", str(password)])

        if _truthy(args.get("insecure_ssl")):
            cmd.append("-k")
        if _truthy(args.get("follow_redirect")):
            cmd.append("-r")
        if _truthy(args.get("retry")):
            cmd.append("--retry")

        request_timeout = args.get("request_timeout")
        if request_timeout:
            cmd.extend(["--timeout", str(request_timeout)])

        proxy = args.get("proxy")
        if proxy:
            cmd.extend(["--proxy", str(proxy)])

        excl_len = args.get("exclude_length")
        if excl_len:
            cmd.extend(["--exclude-length", str(excl_len)])

    # ---- dir-only ----
    if mode == "dir":
        status_codes = args.get("status_codes", DIR_MODE_DEFAULT_STATUS)
        if status_codes:
            cmd.extend(["-s", str(status_codes)])
        status_blacklist = args.get("status_codes_blacklist")
        if status_blacklist:
            cmd.extend(["-b", str(status_blacklist)])
        extensions = args.get("extensions")
        if extensions:
            cmd.extend(["-x", str(extensions)])
        if _truthy(args.get("add_slash")):
            cmd.append("-f")
    elif mode == "fuzz":
        status_blacklist = args.get("status_codes_blacklist")
        if status_blacklist:
            cmd.extend(["-b", str(status_blacklist)])

    # ---- vhost-only ----
    if mode == "vhost":
        if _truthy(args.get("append_domain")):
            cmd.append("--append-domain")
        domain = args.get("domain")
        if domain:
            cmd.extend(["--domain", str(domain)])
        method = args.get("method")
        if method:
            cmd.extend(["-m", str(method)])

    # ---- fuzz-only ----
    if mode == "fuzz":
        method = args.get("method")
        if method:
            cmd.extend(["-m", str(method)])
        data = args.get("data")
        if data is not None and data != "":
            cmd.extend(["-d", str(data)])

    # ---- dns-only ----
    if mode == "dns":
        resolver = args.get("resolver")
        if resolver:
            cmd.extend(["-r", str(resolver)])
        if _truthy(args.get("show_ips")):
            cmd.append("-i")
        if _truthy(args.get("check_cname")):
            cmd.append("-c")
        if _truthy(args.get("wildcard")):
            cmd.append("--wildcard")

    # ---- run ----
    try:
        timeout = int(args.get("timeout", 600))
    except (TypeError, ValueError):
        timeout = 600

    log_info(f"gobuster: running mode={mode} target={url or '(none)'}")
    try:
        result = subprocess.run(
            cmd,
            shell=False,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return f"Error: gobuster scan timed out after {timeout} seconds."
    except FileNotFoundError:
        return "Error: gobuster not found. Install with: sudo apt install -y gobuster"
    except Exception as e:
        log_error("gobuster handler failed", exception=e, extra={"url": url, "mode": mode})
        return f"Error running gobuster: {e}"

    stdout = (result.stdout or "").strip()
    stderr = (result.stderr or "").strip()

    if result.returncode != 0:
        log_warn(
            f"gobuster: non-zero exit {result.returncode} for mode={mode}: "
            f"{stderr[:300]}"
        )
        msg = f"Error: gobuster exited {result.returncode}."
        if stderr:
            msg += f" stderr: {stderr[:1500]}"
        if stdout:
            msg += f"\nPartial stdout:\n{stdout[:1500]}"
        return msg

    if not stdout:
        if stderr:
            return f"No results found. stderr: {stderr[:1000]}"
        return "No results found."

    log_info(f"gobuster: completed mode={mode} ({len(stdout)} bytes stdout)")

    limit = 6000
    if len(stdout) > limit:
        dropped = len(stdout) - limit
        return stdout[:limit] + f"\n... [output truncated, {dropped} more chars]"
    return stdout

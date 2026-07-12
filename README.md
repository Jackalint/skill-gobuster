<div align="center">

# `gobuster`

### Gobuster

_Brute-force enumeration with gobuster: directories, DNS subdomains, virtual hosts, S3/GCS buckets, TFTP, and generic fuzzing._

[![MITRE ATT&CK](https://img.shields.io/static/v1?label=MITRE+ATT%26CK&message=Reconnaissance&color=e63946&style=for-the-badge)](https://attack.mitre.org/tactics/TA0043/) ![approval](https://img.shields.io/static/v1?label=approval&message=not+required&color=success&style=for-the-badge) ![root](https://img.shields.io/static/v1?label=root&message=never&color=success&style=for-the-badge)

</div>

---

## Overview

Wraps the OJ/gobuster CLI. Supports all seven modes: `dir`, `dns`, `vhost`,
`fuzz`, `s3`, `gcs`, `tftp`. Many flags are mode-specific — see the
applicability notes on each parameter below.

## At a Glance

| Property | Value |
| :--- | :--- |
| **MITRE ATT&CK Tactic** | [Reconnaissance](https://attack.mitre.org/tactics/TA0043/) (`TA0043`) |
| **Requires Approval** | No |
| **Requires Root** | Never |

## Installation

<details open>
<summary><b>&nbsp;Install</b></summary>

```bash
sudo apt install -y gobuster
```

</details>

<details>
<summary><b>&nbsp;Verify installation</b></summary>

```bash
command -v gobuster >/dev/null 2>&1
```

</details>

<details>
<summary><b>&nbsp;Uninstall</b></summary>

```bash
sudo apt remove -y gobuster
```

</details>

> [!NOTE]
> Installing gobuster from apt (Go-based brute-forcer for dirs/DNS/vhosts/fuzz).

## Documentation

| File | Contents |
| :--- | :--- |
| [`SKILL.md`](SKILL.md) | Parameter reference, returns, examples, edge cases |
| [`INSTALL.md`](INSTALL.md) | Install / uninstall pipeline |
| [`handler.py`](handler.py) | Python implementation |

---

<div align="center">

<sub>Part of the <b>OpenWar</b> <code>skills/tools</code> collection</sub>

</div>

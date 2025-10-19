# VEA Netcat

Professional Netcat replacement in Python with PTY shell support for penetration testing.

## Features

- **Interactive Shell** - Full PTY shell with persistent `cd` command
- **Command Execution** - Execute single commands remotely
- **File Upload** - Transfer files to target system
- **Multi-threaded** - Handle multiple connections
- **Stealth** - Appears as normal Python script

## Requirements

- Python 3.6+
- Linux/Unix (for PTY mode)

## Installation

```bash
git clone https://github.com/veryacademy057-del/vea_netcat.git
cd vea_netcat
chmod +x vea_netcat.py
```

## Usage

```bash
python3 vea_netcat.py -t <target> -p <port> [options]
```

### Options

```
-l, --listen      Listen mode (server)
-c, --command     Spawn interactive shell
-e, --execute     Execute command
-u, --upload      Upload file
-t, --target      Target IP
-p, --port        Port number
-h, --help        Show help
```

## Examples

### Interactive Shell

**Server:**
```bash
python3 vea_netcat.py -l -p 4444 -c
```

**Client:**
```bash
python3 vea_netcat.py -t 192.168.1.100 -p 4444
```

**Result:**
```bash
bash-5.1$ whoami
veahunter
bash-5.1$ cd /tmp
bash-5.1$ pwd
/tmp
bash-5.1$ ls
file1 file2
```

### Execute Command

```bash
python3 vea_netcat.py -l -p 4444 -e "whoami"
```

### File Upload

```bash
# Receiver
python3 vea_netcat.py -l -p 4444 -u /tmp/file.txt

# Sender
cat myfile.txt | python3 vea_netcat.py -t 192.168.1.100 -p 4444
```

## How It Works

VEA Netcat uses **PTY (Pseudo Terminal)** for interactive shell:

```
Client Socket <──> PTY Master <──> PTY Slave <──> /bin/bash
```

This provides:
- Real terminal emulation
- Persistent directory changes
- Full interactive capabilities
- Tab completion support

## Disclaimer

⚠️ **FOR EDUCATIONAL AND AUTHORIZED TESTING ONLY!**

This tool is for:
- Educational purposes
- Authorized penetration testing
- Security research
- CTF competitions

**Illegal use is prohibited. Always get proper authorization.**

## Author

**VEA Hunter**
- Penetration Testing Student
- Learning: Black Hat Python

## Resources

- **Book:** "Black Hat Python" by Justin Seitz
- **TCP/UDP Basics:** [https://github.com/veryacademy057-del/tcp_udp_basics](https://github.com/veryacademy057-del/tcp_udp_basics)

## License

Educational use only.

---

⭐ Star this repo if you find it useful!

*Stay Ethical. Stay Legal.* 🐍🔐
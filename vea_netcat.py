#!/usr/bin/env python3
import sys
import os
import socket
import getopt
import threading
import subprocess
import pty
import select
import termios
import struct
import fcntl

listen = False
command = False
upload = False
execute = ""
target = ""
upload_destination = ""
port = 0

def usage():
    print("VEA NET TOOLS")
    print("=============")
    print("Usage: vea_netcat.py -t target_host -p port")
    print("-l --listen        - listen on [host]:[port] for incoming connections")
    print("-e --execute=file_to_run - execute the given file upon receiving a connection")
    print("-c --command       - initialize a command shell")
    print("-u --upload=destination - upon receiving connection upload a file and write to [destination]")
    print()
    print("Examples: ")
    print("vea_netcat.py -t 192.168.0.1 -p 5555 -l -c")
    print("vea_netcat.py -t 192.168.0.1 -p 5555 -l -u=c:\\target.exe")
    print("vea_netcat.py -t 192.168.0.1 -p 5555 -l -e=\"cat /etc/passwd\"")
    print("echo 'ABCDEFGHI' | ./vea_netcat.py -t 192.168.11.12 -p 135")
    sys.exit(0)

def client_sender(buffer):
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    try:
        print(f"[*] Connecting to {target}:{port}")
        client.connect((target, port))
        print("[*] Connected successfully!")
        
        if len(buffer):
            client.send(buffer.encode())
        
        while True:
            socket_list = [sys.stdin, client]
            read_sockets, write_sockets, error_sockets = select.select(socket_list, [], [])
            
            for sock in read_sockets:
                if sock == client:
                    data = client.recv(4096)
                    if not data:
                        print("\n[*] Connection closed by server")
                        return
                    sys.stdout.write(data.decode('utf-8', errors='ignore'))
                    sys.stdout.flush()
                else:
                    data = sys.stdin.readline()
                    if data:
                        client.send(data.encode())
            
    except ConnectionRefusedError:
        print(f"[!] Connection refused. Is the server running on {target}:{port}?")
    except KeyboardInterrupt:
        print("\n[*] User terminated.")
    except Exception as e:
        print(f"[!] Exception: {e}")
    finally:
        client.close()

def server_loop():
    global target
    
    if not len(target):
        target = "0.0.0.0"
    
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        server.bind((target, port))
        server.listen(5)
        
        print(f"[*] Listening on {target}:{port}")
        print("[*] Waiting for incoming connections...")
        print("[*] Press Ctrl+C to stop server\n")
        
        while True:
            client_socket, addr = server.accept()
            print(f"[+] Accepted connection from {addr[0]}:{addr[1]}")
            
            client_thread = threading.Thread(target=client_handler,
                                            args=(client_socket,))
            client_thread.daemon = True
            client_thread.start()
            
    except KeyboardInterrupt:
        print("\n[*] Server shutting down...")
    except Exception as e:
        print(f"[!] Server error: {e}")
    finally:
        server.close()
        print("[*] Server closed")

def run_command(command):
    command = command.rstrip()
    
    try:
        output = subprocess.check_output(
            command,
            stderr=subprocess.STDOUT,
            shell=True
        )
        return output
    except Exception as e:
        return f"Failed to execute command: {str(e)}\r\n".encode()

def shell_handler(client_socket):
    print("[*] Spawning PTY shell")
    
    try:
        pid, fd = pty.fork()
        
        if pid == 0:
            os.execv("/bin/bash", ["/bin/bash", "-i"])
        else:
            def read_from_fd():
                while True:
                    try:
                        data = os.read(fd, 1024)
                        if not data:
                            break
                        client_socket.send(data)
                    except:
                        break
            
            def read_from_socket():
                while True:
                    try:
                        data = client_socket.recv(1024)
                        if not data:
                            break
                        os.write(fd, data)
                    except:
                        break
            
            t1 = threading.Thread(target=read_from_fd)
            t2 = threading.Thread(target=read_from_socket)
            t1.daemon = True
            t2.daemon = True
            t1.start()
            t2.start()
            
            t1.join()
            t2.join()
            
            os.close(fd)
            
    except Exception as e:
        print(f"[!] PTY shell error: {e}")
        client_socket.send(f"Failed to spawn PTY shell: {str(e)}\r\n".encode())

def client_handler(client_socket):
    global upload
    global execute
    global command
    
    try:
        if len(upload_destination):
            print(f"[*] File upload mode activated. Destination: {upload_destination}")
            
            file_buffer = b""
            
            while True:
                data = client_socket.recv(1024)
                if not data:
                    break
                else:
                    file_buffer += data
            
            try:
                with open(upload_destination, "wb") as f:
                    f.write(file_buffer)
                
                print(f"[+] File successfully saved to {upload_destination}")
                client_socket.send(f"Successfully saved file to {upload_destination}\r\n".encode())
            except Exception as e:
                print(f"[!] Failed to save file: {e}")
                client_socket.send(f"Failed to save file to {upload_destination}\r\n".encode())
        
        if len(execute):
            print(f"[*] Executing command: {execute}")
            output = run_command(execute)
            client_socket.send(output)
            print(f"[+] Command executed, sent {len(output)} bytes")
        
        if command:
            print("[*] Command shell mode activated")
            shell_handler(client_socket)
    
    except ConnectionResetError:
        print("[!] Connection reset by peer")
    except BrokenPipeError:
        print("[!] Broken pipe")
    except Exception as e:
        print(f"[!] Client handler error: {e}")
    finally:
        try:
            client_socket.close()
        except:
            pass
        print("[*] Client connection closed")

def main():
    global listen
    global command
    global upload
    global execute
    global target
    global upload_destination
    global port
    
    if not len(sys.argv[1:]):
        usage()
    
    try:
        opts, args = getopt.getopt(sys.argv[1:], "hle:t:p:cu:",
                                 ["help", "listen", "execute", "target", "port", "command", "upload"])
    except getopt.GetoptError as err:
        print(str(err))
        usage()
    
    for o, a in opts:
        if o in ("-h", "--help"):
            usage()
        elif o in ("-l", "--listen"):
            listen = True
        elif o in ("-e", "--execute"):
            execute = a
        elif o in ("-c", "--command"):
            command = True
        elif o in ("-t", "--target"):
            target = a
        elif o in ("-p", "--port"):
            port = int(a)
        elif o in ("-u", "--upload"):
            upload_destination = a
        else:
            assert False, "Unhandled Options"
    
    try:
        if not listen and len(target) and port > 0:
            buffer = ""
            client_sender(buffer)
        
        if listen:
            server_loop()
    except KeyboardInterrupt:
        print("\n[*] User interrupted. Exiting...")
        sys.exit(0)

if __name__ == "__main__":
    main()
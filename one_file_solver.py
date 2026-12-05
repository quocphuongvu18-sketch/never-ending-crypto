"""Solver một file cho cả 8 level của Never Ending Crypto."""

import socket


HOST = "chal.tuctf.com"
PORT = 30002
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

MORSE = {
    ".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E",
    "..-.": "F", "--.": "G", "....": "H", "..": "I", ".---": "J",
    "-.-": "K", ".-..": "L", "--": "M", "-.": "N", "---": "O",
    ".--.": "P", "--.-": "Q", ".-.": "R", "...": "S", "-": "T",
    "..-": "U", "...-": "V", ".--": "W", "-..-": "X", "-.--": "Y",
    "--..": "Z",
    "-----": "0", ".----": "1", "..---": "2", "...--": "3",
    "....-": "4", ".....": "5", "-....": "6", "--...": "7",
    "---..": "8", "----.": "9",
}


def dec_morse(line):
    return "".join(MORSE[token] for token in line.strip().split())


def un_l2(seq):
    """Đảo phép seq[0::3] + seq[1::3] + seq[2::3]."""
    n = len(seq)
    r0 = (n + 2) // 3
    r1 = (n + 1) // 3
    p0 = seq[:r0]
    p1 = seq[r0:r0 + r1]
    p2 = seq[r0 + r1:]

    out = []
    for i in range(n):
        if i % 3 == 0:
            out.append(p0[i // 3])
        elif i % 3 == 1:
            out.append(p1[i // 3])
        else:
            out.append(p2[i // 3])

    return "".join(out) if isinstance(seq, str) else out


class Client:
    def __init__(self):
        self.sock = socket.create_connection((HOST, PORT), timeout=20)
        self.sock.settimeout(20)
        self.buffer = ""

    def recv_until_any(self, markers):
        while True:
            for marker in markers:
                if marker in self.buffer:
                    end = self.buffer.index(marker) + len(marker)
                    text = self.buffer[:end]
                    self.buffer = self.buffer[end:]
                    return marker, text

            data = self.sock.recv(4096)
            if not data:
                return None, self.buffer
            self.buffer += data.decode(errors="replace")

    def recv_line(self):
        while "\n" not in self.buffer:
            data = self.sock.recv(4096)
            if not data:
                text = self.buffer
                self.buffer = ""
                return text
            self.buffer += data.decode(errors="replace")

        end = self.buffer.index("\n") + 1
        text = self.buffer[:end]
        self.buffer = self.buffer[end:]
        return text

    def send_line(self, text):
        self.sock.sendall((text + "\n").encode())

    def close(self):
        self.sock.close()


def print_remaining(client, prefix=""):
    """In marker đã nhận cùng toàn bộ dữ liệu còn lại của server."""
    print(prefix, end="")
    if client.buffer:
        print(client.buffer, end="")
        client.buffer = ""

    old_timeout = client.sock.gettimeout()
    client.sock.settimeout(1.0)
    try:
        while True:
            data = client.sock.recv(4096)
            if not data:
                break
            print(data.decode(errors="replace"), end="")
    except socket.timeout:
        pass
    finally:
        client.sock.settimeout(old_timeout)


def make_decoder(level, oracle_cipher):
    """Tạo hàm giải mã tương ứng với level và kết quả oracle."""
    if level == 0:
        return AZ, lambda challenge: dec_morse(challenge)

    if level == 1 or level == 3:
        substitution = dec_morse(oracle_cipher)
        inverse = {substitution[i]: AZ[i] for i in range(26)}
        return substitution, lambda challenge: "".join(
            inverse[ch] for ch in dec_morse(challenge)
        )

    if level == 2:
        return dec_morse(oracle_cipher), lambda challenge: un_l2(
            dec_morse(challenge)
        )

    if level == 4 or level == 6:
        raw = dec_morse(oracle_cipher)
        substitution = un_l2(raw)
        inverse = {substitution[i]: AZ[i] for i in range(26)}

        def decode(challenge):
            text = un_l2(dec_morse(challenge))
            return "".join(inverse[ch] for ch in text)

        return substitution, decode

    if level == 5:
        key = dec_morse(oracle_cipher)

        def decode(challenge):
            text = dec_morse(challenge)
            return "".join(
                AZ[(AZ.index(ch) - AZ.index(key[i % len(key)])) % 26]
                for i, ch in enumerate(text)
            )

        return key, decode

    if level == 7:
        unmixed = un_l2(oracle_cipher.split())
        reverse = {
            (position, unmixed[index * 8 + position]): AZ[index]
            for position in range(8)
            for index in range(26)
        }

        def decode(challenge):
            tokens = un_l2(challenge.split())
            return "".join(
                reverse[(i % 8, token)] for i, token in enumerate(tokens)
            )

        return "period-8 token table", decode

    raise ValueError(f"Level không hợp lệ: {level}")


def oracle_text(level):
    if level == 5:
        return "A" * 56
    if level == 7:
        return "".join(ch * 8 for ch in AZ)
    return AZ


def solve_all():
    client = Client()
    try:
        _, menu = client.recv_until_any(["What level?"])
        print(menu.strip())

        for level in range(8):
            client.send_line(str(level))
            _, prompt = client.recv_until_any(["Give me text:"])
            print(f"\n--- Level {level} ---")
            print(prompt.strip())

            client.send_line(oracle_text(level))
            client.recv_until_any(["encrypted is "])
            encrypted = client.recv_line().strip()
            _, decode = make_decoder(level, encrypted)
            print("Oracle received:", encrypted)

            rounds = 0
            while True:
                marker, text = client.recv_until_any(
                    ["Decrypt ", "Complete", "What level?", "TUCTF"]
                )

                if marker is None:
                    raise ConnectionError("Server đóng kết nối")

                if marker == "Decrypt ":
                    challenge = client.recv_line().strip()
                    answer = decode(challenge)
                    client.send_line(answer)
                    rounds += 1

                    if rounds <= 2 or rounds % 10 == 0:
                        print(f"Round {rounds}: {answer}")
                    continue

                print(f"Level {level} hoàn thành sau {rounds} vòng")

                if marker == "TUCTF":
                    print_remaining(client, text)
                    return
                if marker == "What level?":
                    print(text.strip())
                    break

                next_marker, tail = client.recv_until_any(["What level?", "TUCTF"])
                if next_marker == "TUCTF":
                    print_remaining(client, tail)
                    return
                print(tail.strip())
                break

        # Sau level cuối, flag đôi khi được gửi sau một prompt menu.
        if client.buffer:
            print(client.buffer, end="")
            client.buffer = ""

        while True:
            try:
                data = client.sock.recv(4096)
            except socket.timeout:
                break
            if not data:
                break
            print(data.decode(errors="replace"), end="")
    finally:
        client.close()


if __name__ == "__main__":
    try:
        solve_all()
    except (ConnectionResetError, ConnectionAbortedError, BrokenPipeError) as exc:
        print(f"\nServer đã đóng kết nối: {exc}")
        print("Hãy kiểm tra server chal.tuctf.com:30002 hoặc thử lại sau.")
    except (TimeoutError, OSError) as exc:
        print(f"\nLỗi mạng: {exc}")

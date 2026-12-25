#!/usr/bin/env python3
"""Apklausia CS 1.6 serverį (A2S per UDP) ir papildo stats.json.

Naudojimas: query.py <host:port> <stats.json>
"""
import json
import os
import socket
import struct
import sys
import time

KEEP_DAYS = 365
SAME_SESSION = 60  # tiek sekundžių gali skirtis apskaičiuota to paties prisijungimo pradžia
TRIES = 4
TIMEOUT = 4
HEADER = b"\xff\xff\xff\xff"
INFO = HEADER + b"TSource Engine Query\x00"


def ask(sock, payload):
    sock.send(payload)
    data = sock.recv(8192)
    if data[:4] != HEADER:
        raise ValueError("suskaidytas arba nežinomas atsakymas")
    return data[4:]


def cstr(data, pos):
    end = data.index(b"\x00", pos)
    return data[pos:end].decode("utf-8", "replace"), end + 1


def query_info(sock):
    data = ask(sock, INFO)
    if data[:1] == b"A":  # serveris prašo pakartoti su „challenge“
        data = ask(sock, INFO + data[1:5])
    # Senesni HLDS gali pirma atsiųsti senojo formato paketą („m“), tada naująjį („I“).
    for _ in range(3):
        if data[:1] == b"I":
            break
        data = sock.recv(8192)[4:]
    if data[:1] != b"I":
        raise ValueError("netikėtas A2S_INFO atsakymas")
    name, pos = cstr(data, 2)
    map_name, pos = cstr(data, pos)
    _, pos = cstr(data, pos)
    _, pos = cstr(data, pos)
    _, players, maximum, bots = struct.unpack_from("<HBBB", data, pos)
    return {
        "name": name,
        "map": map_name,
        "humans": max(players - bots, 0),
        "bots": bots,
        "max": maximum,
    }


def query_players(sock):
    data = ask(sock, HEADER + b"U\xff\xff\xff\xff")
    if data[:1] == b"A":
        data = ask(sock, HEADER + b"U" + data[1:5])
    if data[:1] != b"D":
        raise ValueError("netikėtas A2S_PLAYER atsakymas")
    pos, players = 2, []
    for _ in range(data[1]):
        name, pos = cstr(data, pos + 1)
        score, seconds = struct.unpack_from("<if", data, pos)
        pos += 8
        if name:
            players.append({"name": name, "score": score, "seconds": max(0, int(seconds))})
    return sorted(players, key=lambda p: -p["score"])


def mark_bots(players, count, known):
    """Pažymi botus: A2S jų neatskiria, bet variklis botams nenustato prisijungimo laiko.

    Todėl boto „laikas“ yra visas serverio veikimo laikas, vienodas visiems botams ir
    ilgesnis už bet kurio žmogaus. Taip atpažinti vardai įsimenami, nes po žmogaus į tą
    pačią vietą atėjęs botas gali paveldėti jo laiką.
    """
    longest = max((p["seconds"] for p in players), default=0)
    same = [p["name"] for p in players if longest - p["seconds"] <= 2]
    if 2 <= len(same) <= count:
        known.update(same)
    ranked = sorted(players, key=lambda p: (p["name"] in known, p["seconds"]), reverse=True)
    for index, player in enumerate(ranked):
        player["bot"] = index < count


def log_sessions(sessions, players, map_name, now):
    """Žaidimo žurnalas: [vardas, nuo, iki, mapas, prisijungimo laikas].

    Pasikeitus mapui tas pats prisijungimas tęsiamas nauja eilute, todėl
    kiekvieno mapo valandas galima sumuoti atskirai.
    """
    for player in players:
        if player["bot"]:
            continue
        name, joined = player["name"], now - player["seconds"]
        last = next((row for row in reversed(sessions) if row[0] == name), None)
        same = last is not None and abs(last[4] - joined) <= SAME_SESSION
        if same and last[3] == map_name:
            last[2] = now
            continue
        # Laikai negali persidengti, kitaip valandos būtų skaičiuojamos dukart.
        start = max(joined, last[2]) if last else joined
        sessions.append([name, start, now, map_name, last[4] if same else joined])


def attempt(fn, address):
    for number in range(TRIES):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
                sock.settimeout(TIMEOUT)
                sock.connect(address)
                return fn(sock)
        except (OSError, ValueError, struct.error, IndexError) as error:
            print(f"{fn.__name__} bandymas {number + 1}: {error!r}")
            time.sleep(1)
    return None


def main():
    target, path = sys.argv[1], sys.argv[2]
    host, port = target.rsplit(":", 1)
    address = (host, int(port))

    old = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as file:
            old = json.load(file)
    history = old.get("history", [])
    sessions = old.get("sessions", [])
    bot_names = set(old.get("botNames", []))

    now = int(time.time())
    info = attempt(query_info, address)
    players = (attempt(query_players, address) if info else None) or []
    if info:
        mark_bots(players, info["bots"], bot_names)
        log_sessions(sessions, players, info["map"], now)

    # Istorijos eilutė: [laikas, žmonės, botai, mapas]; neatsakius – [laikas, null, null, null].
    history = [row for row in history if row[0] > now - KEEP_DAYS * 86400]
    history.append(
        [now, info["humans"], info["bots"], info["map"]] if info else [now, None, None, None]
    )

    result = {
        "server": target,
        "updated": now,
        "online": info is not None,
        "info": info,
        "players": players,
        "botNames": sorted(bot_names),
        "sessions": sessions,
        "history": history,
    }
    with open(path, "w", encoding="utf-8") as file:
        json.dump(result, file, ensure_ascii=False, separators=(",", ":"))
    print(json.dumps({k: v for k, v in result.items() if k not in ("history", "sessions")}, ensure_ascii=False))


if __name__ == "__main__":
    main()

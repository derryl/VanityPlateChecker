#!/usr/bin/env python3
"""Check California DMV personalized license plate availability.

Zero dependencies — uses only the Python 3 standard library.

Usage:
    python3 find_plate.py PLATE [PLATE ...]
    python3 find_plate.py GOBEARS XKCD42 "HI MOM"
"""

import sys
import re
import urllib.request
import urllib.parse
import http.cookiejar
import json

INIT_URL  = "https://www.dmv.ca.gov/wasapp/ipp2/initPers.do"
START_URL = "https://www.dmv.ca.gov/wasapp/ipp2/startPers.do"
CHECK_URL = "https://www.dmv.ca.gov/wasapp/ipp2/checkPers.do"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:146.0) Gecko/20100101 Firefox/146.0",
    "Origin": "https://www.dmv.ca.gov",
}


def create_session() -> urllib.request.OpenerDirector:
    """Establish a DMV session that can check plates.

    Flow: GET initPers.do  ->  POST startPers.do (acknowledge terms)
    This seeds the server-side session so checkPers.do accepts requests.
    """
    opener = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())
    )

    # 1. GET initPers.do — creates JSESSIONID
    opener.open(urllib.request.Request(INIT_URL, headers=HEADERS))

    # 2. POST startPers.do — acknowledge terms, seeds session for plate checks
    ack = urllib.parse.urlencode({"acknowledged": "true", "_acknowledged": "on"}).encode()
    opener.open(urllib.request.Request(START_URL, data=ack, headers={
        **HEADERS,
        "Content-Type": "application/x-www-form-urlencoded",
        "Referer": INIT_URL,
    }))

    return opener


def check_plate(opener: urllib.request.OpenerDirector, plate: str,
                plate_type: str = "R", vehicle_type: str = "AUTO") -> dict:
    """Check a single plate. Returns the DMV JSON response."""
    params = {
        "plateType": plate_type,
        "kidsPlate": "",
        "plateNameLow": "environmental",
        "plateName": "Environmental",
        "plateLength": "7",
        "vetDecalCd": "",
        "centeredPlateLength": "0",
        "platechecked": "no",
        "imageSelected": "none",
        "vehicleType": vehicle_type,
        "vetDecalDesc": "",
    }
    for i in range(14):
        params[f"plateChar{i}"] = plate[i] if i < len(plate) else ""

    body = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(CHECK_URL, data=body, headers={
        **HEADERS,
        "Content-Type": "application/x-www-form-urlencoded",
        "Referer": START_URL,
    })
    return json.loads(opener.open(req).read())


def validate_plate(text: str) -> str:
    """Validate and normalize a plate string."""
    plate = text.strip().upper()
    if not plate:
        print("Error: plate cannot be empty.", file=sys.stderr)
        sys.exit(1)
    if not re.match(r'^[A-Z0-9 /]+$', plate):
        print("Error: plates may only contain letters, numbers, spaces, and /",
              file=sys.stderr)
        sys.exit(1)
    if len(plate) > 7:
        print(f"Warning: trimming to 7 characters (was {len(plate)})", file=sys.stderr)
        plate = plate[:7]
    return plate


def main() -> None:
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} PLATE [PLATE ...]")
        print(f'  e.g. {sys.argv[0]} GOBEARS XKCD42 "HI MOM"')
        sys.exit(1)

    plates = [validate_plate(p) for p in sys.argv[1:]]

    opener = create_session()

    for plate in plates:
        sys.stdout.write(f"  {plate:8s} ... ")
        sys.stdout.flush()
        try:
            result = check_plate(opener, plate)
            if result.get("success"):
                print("\033[32m✓ AVAILABLE\033[0m")
            else:
                code = result.get("code", "")
                msg = result.get("message", "")
                if code == "NOT_AVAILABLE":
                    print("\033[31m✗ taken\033[0m")
                elif code == "PLATE_INVALID":
                    print(f"\033[33m✗ invalid ({msg})\033[0m")
                else:
                    print(f"\033[33m✗ {code} — {msg}\033[0m")
        except Exception as e:
            print(f"\033[31m✗ error: {e}\033[0m", file=sys.stderr)


if __name__ == "__main__":
    main()

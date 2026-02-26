# VanityPlateChecker

Check availability of personalized (vanity) plates on the CA DMV website.

![FUUGIIT](fuugiit.jpg)

## Usage

```
python3 find_plate.py GOBEARS XKCD42 "HI MOM"
  GOBEARS  ... ✗ taken
  XKCD42   ... ✓ AVAILABLE
  HI MOM   ... ✗ taken
```

Check as many plates as you want in a single run.

## Requirements

Python 3 (no third-party packages needed).

## How it works

Hits the CA DMV's plate-check JSON API directly (`checkPers.do`) after establishing a session through their standard init/start handshake. No headless browser, no Selenium, no scraping — just plain HTTP requests.

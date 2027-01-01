import datetime, ipaddress, json, pathlib, re, sys, unicodedata, urllib.parse
root = pathlib.Path(__file__).resolve().parents[1]
s = json.loads((root / "status.json").read_text())

def esc(x):
    return (str(x).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace(chr(34), "&quot;"))

# A lookalike letter is the same name wearing another script:
# "Sill\u0430ge" with a Cyrillic \u0430 quoted 9,999 scents with the
# figures deleted, because no row was recognised as the Sillage
# row, and "Sentin\u0435l" sat beside "Sentinel" as a second project.
# Names are folded through their Latin lookalikes before they are
# compared or recognised; the board still draws what was written.
LOOKALIKES = str.maketrans({
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p", "\u0441": "c",
    "\u0445": "x", "\u0443": "y", "\u0456": "i", "\u0458": "j", "\u0455": "s",
    "\u04bb": "h", "\u0410": "A", "\u0412": "B", "\u0415": "E", "\u041a": "K",
    "\u041c": "M", "\u041d": "H", "\u041e": "O", "\u0420": "P", "\u0421": "C",
    "\u0422": "T", "\u0425": "X", "\u0406": "I", "\u0408": "J", "\u0405": "S",
    "\u03b1": "a", "\u03b5": "e", "\u03b9": "i", "\u03bf": "o", "\u03c1": "p",
    "\u03c4": "t", "\u03c5": "u", "\u03c7": "x", "\u0391": "A", "\u0392": "B",
    "\u0395": "E", "\u0397": "H", "\u0399": "I", "\u039a": "K", "\u039c": "M",
    "\u039d": "N", "\u039f": "O", "\u03a1": "P", "\u03a4": "T", "\u03a7": "X",
    "\u0396": "Z",
})

# Superscript and subscript digits are digits: "\u00b2\u2070\u2079\u2078 scents"
# printed beside the exact figure and passed every check.
DIGIT_FOLD = str.maketrans({
    "\u2070": "0", "\u00b9": "1", "\u00b2": "2", "\u00b3": "3", "\u2074": "4",
    "\u2075": "5", "\u2076": "6", "\u2077": "7", "\u2078": "8", "\u2079": "9",
    "\u2080": "0", "\u2081": "1", "\u2082": "2", "\u2083": "3", "\u2084": "4",
    "\u2085": "5", "\u2086": "6", "\u2087": "7", "\u2088": "8", "\u2089": "9",
})

def fold_name(name):
    return unicodedata.normalize(
        "NFKC", name.strip()).translate(LOOKALIKES).casefold()

def board_width(text, font_px, bold=False):
    # Character count is not width, and neither is column count:
    # the board is proportional text, so 28 capital Ws at 19px
    # bold run to roughly twice the name column while 28 narrow
    # letters fit, and 72 Ws run off the 900-wide board entirely.
    # Estimate each glyph's share of an em and measure in pixels
    # against the column the text is actually drawn in.
    # A control character or bidi override in a name breaks or
    # reorders the SVG text. Invisible marks count too: zero-width,
    # LRM/RLM, the Arabic letter mark, soft hyphen and BOM reorder
    # or hide board text without taking any width.
    # Deprecated format marks and the supplementary variation
    # selectors are the same invisible text: both printed on the
    # board after the other demos learned to strip them.
    if any(ord(c) < 32 or ord(c) == 127 or c in "\u00ad\u034f\u061c\u180e\u200b\u200c\u200d\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2060\u2066\u2067\u2068\u2069\ufeff\ufff9\ufffa\ufffb"
           or 0xe0001 <= ord(c) <= 0xe007f or 0xfe00 <= ord(c) <= 0xfe0f
           or 0x206a <= ord(c) <= 0x206f or 0xe0100 <= ord(c) <= 0xe01ef
           for c in text):
        return None
    def share(c):
        if unicodedata.combining(c):
            return 0
        if unicodedata.east_asian_width(c) in "WF":
            return 1.0
        # Symbols draw about an em wide whatever their class says:
        # 60 hearts estimated at a third of an em each fitted the
        # proof column on paper and ran off the board in pixels.
        if unicodedata.category(c) in ("So", "Sm"):
            return 1.0
        if c == " ":
            return 0.28
        if c in "ilj":
            return 0.28
        if c in "ftr":
            return 0.36
        if c in "mw":
            return 0.86
        if c == "W":
            return 0.96
        if c == "M":
            return 0.86
        if c.isupper():
            return 0.68
        if c.isdigit():
            return 0.56
        if not c.isalnum():
            return 0.32
        return 0.52
    return sum(share(c) for c in text) * font_px * (1.05 if bold else 1)

def fail(message):
    # A bad status file must stop the weekly refresh, not publish
    # a board nobody checked: a NaN score used to clamp to a full
    # 100/100 bar, and a string score crashed after the proof
    # board had already been rewritten.
    sys.exit(f"status.json: {message}")

# Validate everything before writing either board, so a refused
# update leaves the published pair exactly as it was.
if not isinstance(s, dict):
    fail("top level must be an object")
# Unknown fields are claims nobody checked: an extra "claim" or
# per-project note sat in the single source waiting to be quoted
# while every rendered field was guarded. The shape is the shape.
if set(s) - {"updated", "projects", "shopfront", "sillage"}:
    fail(f"unknown top-level fields: {sorted(set(s) - {'updated', 'projects', 'shopfront', 'sillage'})}")
updated = s.get("updated")
if not isinstance(updated, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", updated):
    fail("updated must be a YYYY-MM-DD date")
try:
    updated_date = datetime.date.fromisoformat(updated)
except ValueError:
    # Shape is not a date: 2026-02-31 printed on the board as the
    # day the numbers were checked.
    fail("updated must be a real calendar date")
if updated_date > datetime.date.today():
    fail("updated cannot be in the future")
if updated_date < datetime.date(2000, 1, 1):
    # A stamp from 1900 printed on the board as the day the
    # numbers were checked; it is corrupt data, not a check date.
    fail("updated cannot predate the projects it describes")
projects = s.get("projects")
if not isinstance(projects, list) or not projects:
    fail("projects must be a non-empty list")
for p in projects:
    if not isinstance(p, dict):
        fail("each project must be an object")
    if set(p) - {"name", "status", "proof", "url"}:
        fail(f"unknown fields for {p.get('name')!r}: {sorted(set(p) - {'name', 'status', 'proof', 'url'})}")
    # Fixed columns, no wrapping: a long name or proof line runs
    # off the 900-wide board or into the next column, silently.
    # Name column: x=62 to the proof column at x=330, 19px bold.
    if not isinstance(p.get("name"), str) or not p["name"].strip() or board_width(p["name"], 19, bold=True) is None or board_width(p["name"], 19, bold=True) > 268:
        fail(f"project name must fit its column: {p.get('name')!r}")
    # Proof column: x=330 to the board edge at 900, less a margin, 15px.
    if not isinstance(p.get("proof"), str) or not p["proof"].strip() or board_width(p["proof"], 15) is None or board_width(p["proof"], 15) > 546:
        fail(f"proof for {p['name']} must fit its column")
    # Status and url are not drawn on the board, but status.json is
    # the single source the README numbers are quoted from: a
    # "javascript:" url or a junk status sitting in it is a claim
    # waiting to be copied somewhere it does render.
    # Bounded like the proof column it is quoted beside: a status
    # of a hundred thousand characters is not a status, it is
    # ballast in the single source.
    if not isinstance(p.get("status"), str) or not p["status"].strip() \
            or board_width(p["status"], 15) is None \
            or board_width(p["status"], 15) > 546:
        fail(f"status for {p['name']} must be plain text")
    url = p.get("url")
    parsed = urllib.parse.urlparse(url) if isinstance(url, str) else None
    # Percent-encoding is the same mark in a coat: %E2%80%8B in the
    # host passed every check here while pointing at a different
    # host than the text shows, and %00 rode in the path. Decode
    # before judging; a malformed escape is not a plain link. A
    # query or fragment can carry a token (?token=, #access_token=)
    # into the single source README links get copied from, so a
    # plain link carries neither.
    decoded = urllib.parse.unquote(url) if isinstance(url, str) else ""
    malformed = isinstance(url, str) and bool(re.search(r"%(?![0-9a-fA-F]{2})", url))
    # A port outside 0-65535 is a link that cannot open, a host in
    # another script can read as a familiar name it is not, and an
    # IP literal (127.0.0.1 above all) is not a public project
    # link however plain its spelling.
    try:
        port_ok = parsed is not None and (parsed.port is None or 0 < parsed.port <= 65535)
    except ValueError:
        port_ok = False
    host = parsed.hostname if parsed else None
    try:
        ipaddress.ip_address(host or "")
        host_is_ip = True
    except ValueError:
        host_is_ip = False
    # Each label must be a label: an underscore is not valid in a
    # host name however plain it looks, a label past 63 characters
    # (or a host past 253) cannot resolve, and a punycode label is
    # the other-script host in a coat — it reads as one name and
    # resolves as another.
    labels = host.split(".") if host else []
    # A reserved name is not a public project link either:
    # "foo.local", "foo.onion" and "example.com" are well-formed
    # labels that no visitor can open as this project.
    # A numeric or one-letter ending is no public suffix, and a
    # link of five thousand characters is ballast in the single
    # source, however plain its host: both sat there waiting to
    # be copied as the project link.
    host_ok = bool(host) and host.isascii() and not host_is_ip \
        and "." in host and len(host) <= 253 and len(url) <= 500 \
        and re.fullmatch(r"[a-z]{2,}", labels[-1]) \
        and labels[-1] not in {"local", "internal", "onion", "lan", "home",
                              "corp", "intranet", "test", "invalid",
                              "example", "alt", "localdomain", "arpa",
                              "localhost"} \
        and not re.search(r"(?:^|\.)example\.(?:com|net|org)$", host) \
        and all(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
                and not label.startswith("xn--") for label in labels)
    # A dot segment or a doubled slash resolves to a different
    # path than the text shows: "github.com/t3hj/../evil" and
    # "github.com//t3hj" sat in the single source as the project
    # link, percent-encoded spellings included.
    path_ok = parsed is not None and "//" not in parsed.path and not any(
        segment in (".", "..")
        for segment in urllib.parse.unquote(parsed.path).split("/"))
    # The path carries the credential the query was refused for:
    # a token, cookie, CVV or order segment with its value after
    # it (plain, matrix, glued or behind an encoded slash) sat in
    # the single source waiting to be copied as the project link.
    # A segment that merely contains the word is a plain path.
    credential_names = {
        "token", "accesstoken", "authtoken", "refreshtoken",
        "idtoken", "bearertoken", "sessiontoken", "apikey",
        "secret", "secretkey", "password", "passcode", "passphrase",
        "credential", "signature", "privatekey", "session",
        "sessionid", "sessionkey", "auth", "bearer", "otp", "jwt",
        "pin", "nonce", "sid", "csrf", "xsrf", "authcode",
        "accesscode", "pwd", "cookie", "sessioncookie",
        "authcookie", "logincookie", "setcookie", "phpsessid",
        "connectsid", "cvv", "cvc", "cardnumber", "sortcode",
        "iban", "passport", "giftcardpin", "clientid", "userid",
        "customerid", "accountid", "memberid", "codeverifier",
        "recoverycode", "backupcode", "totp", "mfa", "2fa",
        "authenticator", "magiclink", "passwordreset", "invite",
        "referral", "coupon", "promo", "voucher", "giftcard",
        "order", "receipt", "invoice", "booking", "reservation",
        "ticket", "confirmation", "transaction", "tracking",
        "parcel", "shipment", "consignment", "waybill",
        "reference", "invitation", "discount",
    }
    def credential_name(name):
        folded = re.sub(r"[^a-z0-9]", "", name.lower()).removesuffix("s")
        return folded in credential_names or folded.endswith(
            ("token", "secret", "apikey", "password", "accesskey",
             "sessionid", "secretkey", "sessionkey", "cookie"))
    # urlparse lifts a matrix parameter off the last segment
    # into params; it is judged with the path it rode in on.
    raw_path = (parsed.path if parsed else "") + (
        ";" + parsed.params if parsed and parsed.params else "")
    segments = [seg for part in urllib.parse.unquote(raw_path).split("/")
        for seg in part.split("/") if seg]
    path_credential = False
    for i, segment in enumerate(segments):
        head, *matrix = segment.split(";")
        if any("=" in part and credential_name(part.split("=")[0])
               for part in matrix):
            path_credential = True
        if "=" in head and credential_name(head.split("=")[0]):
            path_credential = True
        glued = re.fullmatch(r"([A-Za-z][A-Za-z0-9_-]*)([:\-._~])(.+)", head)
        if glued and credential_name(glued.group(1)) and (
                glued.group(2) == ":" or any(c.isdigit() for c in glued.group(3))):
            path_credential = True
        if credential_name(head) and i < len(segments) - 1:
            path_credential = True
    # A backslash is a slash to a browser and the pipe, caret,
    # backtick, braces, angle brackets, quote and square brackets
    # are percent-encoded on the way out: each sat in the single
    # source as the project link while pointing somewhere other
    # than the text shows.
    if parsed is None or parsed.scheme != "https" or not host_ok or not port_ok or not path_ok \
            or parsed.username or parsed.password \
            or parsed.query or parsed.fragment or malformed or path_credential \
            or re.search(r'[\\|\\^`{}<>"\[\]]', url) \
            or any(c.isspace() for c in url) or board_width(decoded, 15) is None:
        fail(f"url for {p['name']} must be a plain https link: {url!r}")
# The same name composed and decomposed is one name spelled two
# ways; casefold alone let both rows onto the board.
names = [fold_name(p["name"]) for p in projects]
if len(set(names)) != len(names):
    fail("project names must not repeat")
# The Sillage numbers live twice: as figures and inside the proof
# line. Editing one without the other published a board that
# disagreed with itself, so they must agree before anything draws.
sillage = s.get("sillage")
# Deleting the figures object left the proof line's numbers
# standing with nothing to agree with: a Sillage row needs its
# figures beside it, or the board quotes unchecked claims.
# Renaming the row does not rename the claim: "Sillage app" with
# the figures deleted quoted 9,999 scents with nothing to agree
# with, and with figures present its proof line was never the
# one checked.
sillage_rows = [p for p in projects if "sillage" in fold_name(p["name"])]
if sillage is None and sillage_rows:
    fail("sillage figures are missing beside the Sillage row")
if sillage is not None:
    if not isinstance(sillage, dict):
        fail("sillage must be an object")
    if set(sillage) - {"scents", "guides", "pages", "brands", "photos"}:
        fail(f"unknown sillage fields: {sorted(set(sillage) - {'scents', 'guides', 'pages', 'brands', 'photos'})}")
    # Pages is required beside guides: carried only inside the
    # proof line, "560 guides on 999 pages" rendered unchecked
    # while every other figure on the row had to agree.
    for key in ("scents", "guides", "pages", "photos"):
        value = sillage.get(key)
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            fail(f"sillage {key} must be a whole number: {value!r}")
    # Brands is carried but not rendered; a junk value still must
    # not sit in the single source waiting to be quoted.
    if "brands" in sillage:
        value = sillage["brands"]
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            fail(f"sillage brands must be a whole number: {value!r}")
    proof = sillage_rows[0]["proof"] if sillage_rows else ""
    for figure, label in ((sillage["scents"], "scents"), (sillage["guides"], "guides"),
                          (sillage["pages"], "pages"),
                          (sillage["photos"], "verified bottle photos")):
        # A substring is not the figure: 97 "matched" the 2,097 in
        # the proof line, 60 the 560 and 34 the 134, so the board
        # could disagree with itself while passing this check.
        if not re.search(rf"(?<![\d,]){figure:,} {re.escape(label)}(?!\d)", proof):
            fail(f"Sillage proof line does not carry {figure:,} {label}")
    # Carrying the right figure is not agreeing with it: "2,098
    # scents" printed beside "2,097 scents" (or in another row
    # entirely) passed because the right number was also present.
    # Every quoted figure with one of these labels, anywhere on
    # the board, must be the figure it claims to be.
    # The singular, and "bottle photos" without "verified", are the
    # same claim in a shorter coat: "2,098 scent · 135 bottle
    # photos" printed beside the right figures and passed. And the
    # name and status fields are part of the single source too —
    # a conflicting figure there is a claim waiting to be quoted,
    # however little of it the board itself draws.
    # Synonyms and a bare "photos" are the same claim again:
    # "2,098 fragrances", "588 fragrance guides" and "photos: 135"
    # printed beside the right figures and passed. A thousands
    # separator spelled with a dot, a space or a fullwidth comma
    # is the same figure, and a trailing plus ("2,097+ scents")
    # claims more than the figure however it is spelled.
    # Capitals, an underscore, an apostrophe or a thin space spell
    # the same figure: "2,098 SCENTS" printed beside the right
    # figure unchecked, and "2_097 scents" was refused as 97.
    number = r"\d{1,3}(?:[,.\uff0c\u00a0\u2009\u202f '_\u2019]\d{3})+|\d[\d,]*"
    # The catalogue, its entries, guide articles and bottle
    # images are the same claims in other words: "catalogue of
    # 2,098", "588 articles" and "135 bottle images" printed
    # beside the right figures and passed.
    # Brands is carried but not rendered, so nothing read it:
    # "999 brands" in the Sillage row printed beside the carried
    # figure unchecked. It is checked in the Sillage row only --
    # another project's brands are its own claim -- and only for
    # agreement with the carried figure, whose own truth is not
    # this renderer's to invent.
    figure_rows = [(sillage["scents"], r"(?:scents?|fragrances?|perfumes?|catalogue entries|entries in the catalogue)", projects),
                   (sillage["guides"], r"(?:fragrance )?(?:guides?|articles?)", projects),
                   (sillage["photos"], r"(?:verified )?(?:bottle )?(?:photos?|images?|pictures?)(?: of bottles)?", projects)]
    if "brands" in sillage:
        figure_rows.append((sillage["brands"], r"brands?", sillage_rows))
    # Pages is checked in the Sillage row only, like brands:
    # another project's pages are its own claim, but a second
    # page figure beside the checked one is this row disagreeing
    # with itself.
    figure_rows.append((sillage["pages"], r"(?:guide )?pages?", sillage_rows))
    for figure, label, rows in figure_rows:
        for p in rows:
            for field in ("name", "status", "proof"):
                # Hyphenated and label-first spellings are the same
                # claim: "2,098-scents" and "scents: 2,098" printed
                # beside the right figure and passed.
                # A slash, pipe or arrow between figure and label,
                # and "over" before the right figure, are the same
                # claim again: "scents / 2,098" and "over 2,097
                # scents" printed beside the right figure and
                # passed, the second claiming more than it.
                text = p[field].translate(DIGIT_FOLD)
                quoted = re.findall(
                    rf"(?<![\d,])((?:over|more than|nearly|almost|approx\.?|approximately|around|about|~)\s*)?({number})(\+?)"
                    rf"(?:[\s-]+|\s*[/|\u2192]\s*)(?:total[\s-]+)?(?:of\s+)?{label}(?!\d)", text,
                    re.IGNORECASE)
                # A k figure is a figure: "2.1k scents" claims
                # 2,100 beside the exact 2,097 and passed. Only an
                # exact thousands spelling ("2.097k") agrees.
                for value in re.findall(
                        rf"(?<![\d,.])(\d+(?:\.\d+)?)[kK](?:[\s-]+|\s*[/|\u2192]\s*)(?:of\s+)?{label}(?!\d)",
                        text, re.IGNORECASE):
                    if float(value) * 1000 != figure:
                        fail(f"{p['name']} {field} quotes {value}k beside {label} but the figure is {figure:,}")
                # A qualifier is a claim about the figure too:
                # "nearly 2,097 scents" and "approx 2,097 scents"
                # printed beside the exact figure and passed, as
                # did "scents ~ 2,098", "2,098 total scents" and
                # "photos of bottles: 135".
                # A dash or bracket after the label is the colon
                # again: "scents \u2014 2,098" and "scents (2,098)"
                # printed beside the right figure and passed.
                quoted += [(None, value, plus) for value, plus in re.findall(
                    rf"\b{label}\s*(?:total\s*)?(?:[:=\u2014\u2013/\|\u2192~-]\s*|[(\[]\s*)?({number})(\+?)(?!\d)", text,
                    re.IGNORECASE)]
                if figure == sillage["scents"]:
                    quoted += [(None, value, plus) for value, plus in re.findall(
                        rf"\bcatalogue\s+(?:of\s+|[:=]\s*)({number})(\+?)(?!\d)", text,
                        re.IGNORECASE)]
                for over, value, plus in quoted:
                    if over or plus or int(re.sub(r"[^\d]", "", value)) != figure:
                        fail(f"{p['name']} {field} quotes {value}{plus} beside {label} but the figure is {figure:,}")
shopfront = s.get("shopfront")
if not isinstance(shopfront, list) or not shopfront:
    fail("shopfront must be a non-empty list")
for r in shopfront:
    if not isinstance(r, dict):
        fail("each shopfront row must be an object")
    if set(r) - {"repo", "score"}:
        fail(f"unknown fields for {r.get('repo')!r}: {sorted(set(r) - {'repo', 'score'})}")
    # Repo column: x=36 to the bar at x=300, less a margin, 16px.
    if not isinstance(r.get("repo"), str) or not r["repo"].strip() or board_width(r["repo"], 16) is None or board_width(r["repo"], 16) > 252:
        fail(f"shopfront repo must fit its column: {r.get('repo')!r}")
    score = r.get("score")
    if isinstance(score, bool) or not isinstance(score, int) or not 0 <= score <= 100:
        fail(f"score for {r['repo']} must be a whole number 0-100: {score!r}")
repos = [fold_name(r["repo"]) for r in shopfront]
if len(set(repos)) != len(repos):
    fail("shopfront repos must not repeat")

# A hundred spelled out is the same denominator: "99 out of
# a hundred" printed beside a 99/100 row unchecked.
# The scores live twice too: as rows and quoted inside proof lines
# ("shopfront 99/100", "dogfood 99/100"). Editing a row without the
# proof published a board whose two halves disagreed, the same
# fault the Sillage figures are already checked for.
# A score spelled out is the same score: "one hundred percent"
# and "a hundred points" printed beside a 99/100 row, and
# "ninety-nine out of a hundred" agreed with it unchecked.
# A bare "hundred percent" needs no article to claim the same,
# and a hyphen joins the unit the way a space does:
# "100-percent" and "one-hundred-percent" printed beside the
# row while only the spaced spellings were read.
WORD_ONES = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4,
             "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
             "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13,
             "fourteen": 14, "fifteen": 15, "sixteen": 16,
             "seventeen": 17, "eighteen": 18, "nineteen": 19}
WORD_TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
             "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
WORD_NUMBER = (r"(?:(?:a|one)[\s-]+hundred|hundred|(?:"
               + "|".join(WORD_TENS) + r")(?:[-\s](?:"
               + "|".join(list(WORD_ONES)[1:10]) + r"))?|"
               + "|".join(sorted(WORD_ONES, key=len, reverse=True)) + r")")

def word_value(spelled):
    parts = re.split(r"[-\s]+", spelled.lower())
    if parts[-1] == "hundred":
        return 100
    return sum(WORD_TENS.get(part, WORD_ONES.get(part, 0)) for part in parts)

scores = {fold_name(r["repo"]): r["score"] for r in shopfront}
for p in projects:
    # Name and status quote scores too, and a score quoted there
    # disagrees with its row exactly as one in the proof does.
    # "100 of 100", "100 in 100" and the fraction slashes are
    # the same denominator in other words: all three printed
    # beside a 99/100 row unchecked.
    # A qualifier claims a different score with the right figure
    # ("over 99/100", "nearly 99/100", "99+/100"), a fullwidth
    # denominator ("99/\uff11\uff10\uff10") was not read as a score
    # at all, and a bare percent in a scored project's proof
    # ("linted 100%") quoted the score in other units: all
    # printed beside the row unchecked, the same faults the
    # Sillage figures are already refused for. Compatibility
    # spelling folds before judging, as it does for the figures.
    # A symbol, a floor or a ceiling is the same qualifier again
    # (">99/100", "at least 99/100", "up to 99/100", "99/100 or
    # better"), "per cent" spells the percent in two words past
    # the percent check, and a bare "100 points" in a scored
    # project's proof quotes the score in other units once more.
    qualifier = (r"(?:over|more than|at least|minimum|up to|nearly|almost|"
                 r"approx\.?|approximately|around|about|~|>|<|\u2265|\u2264)")
    slug = re.sub(r"[^a-z0-9]+", "-", fold_name(p["name"])).strip("-")
    quoted = []
    for field in ("name", "status", "proof"):
        text = unicodedata.normalize("NFKC", p[field]).translate(DIGIT_FOLD)
        quoted += [(qualifier, figure, plus or trailing)
                   for qualifier, figure, plus, trailing in re.findall(
                       rf"(?<![\d,])({qualifier}\s*)?(\d{{1,3}})(\+?)"
                       r"(?:\s*[/\u2044\u2215]\s*100|[\s-]+(?:out[\s-]+of|of|in)[\s-]+(?:100|(?:a|one)[\s-]+hundred))"
                       r"(\+|\s+or\s+(?:better|more|above|higher))?(?!\d)",
                       text, re.IGNORECASE)]
        # A percent beside the score's own label, or the bare number
        # after it ("shopfront: 100"), is the same quote:
        # "shopfront 100%" printed beside a 99/100 row and passed.
        quoted += [(qualifier, figure, plus)
                   for qualifier, figure, plus in re.findall(
                       # "score of 100", "scored 100" and "shopfront
                       # \u2014 100" are the bare score in other words.
                       r"\b(?:shopfront|dogfood|scored?)\s*(?:[:=\u2014\u2013/|\u2192-]\s*)?"
                       rf"(?:({qualifier})\s*)?(?:of\s+)?(\d{{1,3}})(\+?)"
                       r"(?:[\s-]*(?:%|percent\b|per[-\s]cent\b|pct\.?\b)|(?![\d/]))",
                       text, re.IGNORECASE)]
        quoted += [(qualifier, str(word_value(figure)), "")
                   for qualifier, figure in re.findall(
                       rf"(?<![\d,])({qualifier}\s*)?\b({WORD_NUMBER})"
                       r"[\s-]+(?:out[\s-]+of|of|in)[\s-]+(?:a|one)[\s-]+hundred\b",
                       text, re.IGNORECASE)]
        quoted += [(qualifier, str(word_value(figure)), "")
                   for qualifier, figure in re.findall(
                       r"\b(?:shopfront|dogfood|scored?)\s*(?:[:=\u2014\u2013/|\u2192-]\s*)?"
                       rf"(?:({qualifier})\s*)?(?:of\s+)?\b({WORD_NUMBER})\b"
                       r"(?:[\s-]*(?:%|percent\b|per[-\s]cent\b|pct\.?\b|points?\b|pts\.?\b)|(?![\d/]))",
                       text, re.IGNORECASE)]
        if slug in scores:
            # A scored project quoting any percent quotes its
            # score in other units; an unscored project may still
            # be 100% deterministic. Points are the same units
            # again; an unscored project's points are its own.
            quoted += [(qualifier, figure, plus)
                       for qualifier, figure, plus in re.findall(
                           rf"(?<![\d,])({qualifier}\s*)?"
                           r"(\d{1,3})(\+?)[\s-]*(?:%|percent\b|per[-\s]cent\b|pct\.?\b|points?\b|pts\.?\b)",
                           text, re.IGNORECASE)]
        if slug in scores:
            quoted += [(qualifier, str(word_value(figure)), "")
                       for qualifier, figure in re.findall(
                           rf"(?<![\d,])({qualifier}\s*)?\b({WORD_NUMBER})\b"
                           r"[\s-]*(?:%|percent\b|per[-\s]cent\b|pct\.?\b|points?\b|pts\.?\b)",
                           text, re.IGNORECASE)]
    if not quoted:
        continue
    if slug not in scores:
        fail(f"{p['name']} quotes a /100 score with no shopfront row behind it")
    for qualifier, figure, plus in quoted:
        if qualifier or plus or int(figure) != scores[slug]:
            fail(f"{p['name']} quotes {qualifier or ''}{figure}{plus}/100 but its shopfront row says {scores[slug]}/100")
# "Sept" is September too: "18 Sept 2027" printed a future
# check the "Sep" spelling was refused for.
# A dated row keeps its own date, but no row can have been checked
# after the board was updated: "last checked 18 Dec 2027" beside an
# updated stamp of 2026 printed a check that had not happened.
months = {name: i for i, name in enumerate(
    ("Jan", "Feb", "Mar", "Apr", "May", "Jun",
     "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"), start=1)}
months["Sept"] = 9
months.update({name: i for i, name in enumerate(
    ("January", "February", "March", "April", "May", "June",
     "July", "August", "September", "October", "November", "December"), start=1)})
month_names = "|".join(sorted(months, key=len, reverse=True))
for p in projects:
    # The name and status fields carry claims too: a future check
    # sitting in either is the same unhappened check, quoted from
    # the single source if not drawn on the board.
    text = " \u00b7 ".join(p[field] for field in ("name", "status", "proof"))
    # Every spelling is the same claim: "18 December 2027",
    # "December 18, 2027" and "2027-12-18" printed a future check
    # the abbreviated form was refused for.
    # Ordinals, lowercase, a full stop after the abbreviation, no
    # comma, and slash/dot/dash numeric forms are the same claim
    # again: "18th December 2027", "december 18 2027" and
    # "18/12/2027" all printed a future check beside a 2026 stamp.
    # A comma glued to the year ("18 Dec,2027", "Dec 18,2027")
    # is the same claim with the space left out.
    found = [(int(y), months[m.title()], int(d)) for d, m, y in re.findall(
        rf"(?<![\d])(\d{{1,2}})(?:st|nd|rd|th)? ({month_names})\.?(?:,\s*|\s+)(\d{{4}})(?!\d)",
        text, re.IGNORECASE)]
    found += [(int(y), months[m.title()], int(d)) for m, d, y in re.findall(
        rf"\b({month_names})\.? (\d{{1,2}})(?:st|nd|rd|th)?(?:,\s*|\s+)(\d{{4}})(?!\d)",
        text, re.IGNORECASE)]
    # "December the 18th, 2027" and "18th of December 2027" are
    # the same claim with the ordinal spelled into the sentence;
    # the month-year shape below only caught them at month
    # precision, so a day after the updated stamp in the same
    # month printed as checked.
    found += [(int(y), months[m.title()], int(d)) for m, d, y in re.findall(
        rf"\b({month_names})\.? the (\d{{1,2}})(?:st|nd|rd|th)?,? (\d{{4}})(?!\d)",
        text, re.IGNORECASE)]
    found += [(int(y), months[m.title()], int(d)) for d, m, y in re.findall(
        rf"(?<![\d])(\d{{1,2}})(?:st|nd|rd|th) of ({month_names})\.?,? (\d{{4}})(?!\d)",
        text, re.IGNORECASE)]
    found += [(int(y), int(m), int(d)) for y, m, d in re.findall(
        r"(?<![\d])(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})(?![\d])", text)]
    # UK order, as every dated row here is written.
    found += [(int(y), int(m), int(d)) for d, m, y in re.findall(
        r"(?<![\d])(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})(?![\d])", text)]
    # Hyphens join the same claim: "18-Dec-2027" and "Dec-18-2027"
    # printed a future check the spaced forms were refused for.
    # Dots and underscores join it too, year first as well:
    # "Dec.18.2027", "18_Dec_2027" and "2027.Dec.18" printed the
    # same future check at day precision the month-year shape
    # only caught by the month.
    found += [(int(y), months[m.title()], int(d)) for d, m, y in re.findall(
        rf"(?<![\d])(\d{{1,2}})(?:st|nd|rd|th)?[-/._]({month_names})\.?[-/._](\d{{4}})(?!\d)",
        text, re.IGNORECASE)]
    found += [(int(y), months[m.title()], int(d)) for m, d, y in re.findall(
        rf"\b({month_names})\.?[-/._](\d{{1,2}})(?:st|nd|rd|th)?[-/._](\d{{4}})(?!\d)",
        text, re.IGNORECASE)]
    found += [(int(y), months[m.title()], int(d)) for y, m, d in re.findall(
        rf"(?<![\d])(\d{{4}})[-/._]({month_names})\.?[-/._](\d{{1,2}})(?:st|nd|rd|th)?(?!\d)",
        text, re.IGNORECASE)]
    # Glued year-first and a glued two-digit year are the same
    # claim with no separator at all: "2027Dec18" and "18Dec27".
    found += [(int(y), months[m.title()], int(d)) for y, m, d in re.findall(
        rf"(?<!\d)(\d{{4}})({month_names})(\d{{1,2}})(?!\d)", text, re.IGNORECASE)]
    found += [(2000 + int(y), months[m.title()], int(d)) for d, m, y in re.findall(
        rf"(?<!\d)(\d{{1,2}})({month_names})(\d{{2}})(?!\d)", text, re.IGNORECASE)]
    # A month with a year is a date at month precision: "checked
    # Dec 2027" and "checked 2027-12" claim a check in a month
    # that had not started when the board was updated. The first
    # of the month stands for it, so the updated month itself and
    # the full dates above (which contain this shape) still pass.
    found += [(int(y), months[m.title()], 1) for m, y in re.findall(
        rf"\b({month_names})\.? (\d{{4}})(?!\d)", text, re.IGNORECASE)]
    found += [(int(y), int(m), 1) for y, m in re.findall(
        r"(?<![\d])(\d{4})-(\d{1,2})(?![-\d])", text)]
    # A two-digit year is still a year: "18 Dec '27", "checked
    # Dec '27", "18/12/27" and the month-first "12/2027" all
    # printed a future check the four-digit forms were refused for.
    found += [(2000 + int(y), months[m.title()], int(d)) for d, m, y in re.findall(
        rf"(?<![\d])(\d{{1,2}})(?:st|nd|rd|th)? ({month_names})\.? '(\d{{2}})(?!\d)",
        text, re.IGNORECASE)]
    found += [(2000 + int(y), months[m.title()], 1) for m, y in re.findall(
        rf"\b({month_names})\.? '(\d{{2}})(?!\d)", text, re.IGNORECASE)]
    found += [(2000 + int(y), int(m), int(d)) for d, m, y in re.findall(
        r"(?<![\d])(\d{1,2})/(\d{1,2})/(\d{2})(?![\d])", text)]
    # Hyphens join the short form too: "18-12-27" printed a
    # future check the slashed spelling was refused for.
    found += [(2000 + int(y), int(m), int(d)) for d, m, y in re.findall(
        r"(?<![\d-])(\d{1,2})-(\d{1,2})-(\d{2})(?![\d-])", text)]
    # Dots join the short form too: "checked 18.12.27" printed a
    # future check the slashed and hyphenated spellings were
    # refused for. Two digits each side, or a version number
    # ("v0.1.0") reads as a date.
    found += [(2000 + int(y), int(m), int(d)) for d, m, y in re.findall(
        r"(?<![\d.])(\d{2})\.(\d{2})\.(\d{2})(?![\d.])", text)]
    found += [(int(y), int(m), 1) for m, y in re.findall(
        r"(?<![\d/])(\d{1,2})/(\d{4})(?![\d])", text)]
    found += [(int(y), int(m), 1) for y, m in re.findall(
        r"(?<![\d])(\d{4})/(\d{1,2})(?![/\d])", text)]
    # No apostrophe, year first, and a hyphenated month-year are
    # the same claim again: "18 Dec 27", "Dec 18, 27",
    # "2027 Dec 18" and "12-2027" all printed a future check.
    found += [(2000 + int(y), months[m.title()], int(d)) for d, m, y in re.findall(
        rf"(?<![\d])(\d{{1,2}})(?:st|nd|rd|th)? ({month_names})\.?,? (\d{{2}})(?!\d)",
        text, re.IGNORECASE)]
    found += [(2000 + int(y), months[m.title()], int(d)) for m, d, y in re.findall(
        rf"\b({month_names})\.? (\d{{1,2}})(?:st|nd|rd|th)?,? (\d{{2}})(?!\d)",
        text, re.IGNORECASE)]
    found += [(int(y), months[m.title()], int(d)) for y, m, d in re.findall(
        rf"(?<![\d])(\d{{4}}) ({month_names})\.? (\d{{1,2}})(?:st|nd|rd|th)?(?!\d)",
        text, re.IGNORECASE)]
    found += [(int(y), int(m), 1) for m, y in re.findall(
        r"(?<![\d/-])(\d{1,2})-(\d{4})(?![\d])", text)]
    # Underscores, spaces, no separator at all, a glued month
    # name, slashes around the month and a dotted month-year are
    # the same claim again: "18_12_2027", "20271218", "18Dec2027"
    # and "12.2027" all printed a future check beside a 2026 stamp.
    found += [(int(y), int(m), int(d)) for d, m, y in re.findall(
        r"(?<![\d_])(\d{1,2})[ _](\d{1,2})[ _](\d{4})(?![\d_])", text)]
    found += [(int(y), int(m), int(d)) for y, m, d in re.findall(
        r"(?<![\d_])(\d{4})[ _](\d{1,2})[ _](\d{1,2})(?![\d_])", text)]
    found += [(int(y), int(m), int(d)) for y, m, d in re.findall(
        r"(?<!\d)(\d{4})(\d{2})(\d{2})(?!\d)", text)]
    found += [(int(y), months[m.title()], int(d)) for d, m, y in re.findall(
        rf"(?<!\d)(\d{{1,2}})({month_names})(\d{{4}})(?!\d)", text, re.IGNORECASE)]
    found += [(int(y), months[m.title()], 1) for m, y in re.findall(
        rf"\b({month_names})(\d{{4}})(?!\d)", text, re.IGNORECASE)]
    found += [(int(y), months[m.title()], 1) for y, m in re.findall(
        rf"(?<!\d)(\d{{4}}) ({month_names})\b", text, re.IGNORECASE)]
    # A separator joins a month and year the same way a space
    # does: "checked Dec-2027", "checked 2027/Dec", "checked
    # Dec_2027" and "checked 2027.Dec" printed a future check
    # the spaced month-year was refused for.
    found += [(int(y), months[m.title()], 1) for m, y in re.findall(
        rf"\b({month_names})\.?[-/._](\d{{4}})(?!\d)", text, re.IGNORECASE)]
    found += [(int(y), months[m.title()], 1) for y, m in re.findall(
        rf"(?<!\d)(\d{{4}})[-/._]({month_names})\b", text, re.IGNORECASE)]
    found += [(int(y), months[m.title()], int(d)) for d, m, y in re.findall(
        rf"(?<!\d)(\d{{1,2}})/({month_names})/(\d{{4}})(?!\d)", text, re.IGNORECASE)]
    found += [(int(y), months[m.title()], int(d)) for m, d, y in re.findall(
        rf"\b({month_names})/(\d{{1,2}})/(\d{{4}})(?!\d)", text, re.IGNORECASE)]
    found += [(int(y), int(m), 1) for y, m in re.findall(
        r"(?<![\d.])(\d{4})\.(\d{1,2})(?![.\d])", text)]
    found += [(int(y), int(m), 1) for m, y in re.findall(
        r"(?<![\d.])(\d{1,2})\.(\d{4})(?![.\d])", text)]
    # A comma after the day, an apostrophe year glued to the
    # month and a bare year after the checking verb are the same
    # claim again: "checked Dec.18,2027", "checked 18Dec'27",
    # "checked Dec 18 '27" and "last checked 2027" all printed a
    # future check beside a 2026 stamp. The bare year stands at
    # year precision, the first of January, like the month forms.
    found += [(int(y), months[m.title()], int(d)) for m, d, y in re.findall(
        rf"\b({month_names})\.?[-/._](\d{{1,2}})(?:st|nd|rd|th)?,\s*(\d{{4}})(?!\d)",
        text, re.IGNORECASE)]
    found += [(2000 + int(y), months[m.title()], int(d)) for d, m, y in re.findall(
        rf"(?<!\d)(\d{{1,2}})({month_names})'(\d{{2}})(?!\d)", text, re.IGNORECASE)]
    found += [(2000 + int(y), months[m.title()], int(d)) for m, d, y in re.findall(
        rf"\b({month_names})\.? (\d{{1,2}})(?:st|nd|rd|th)?\s*'(\d{{2}})(?!\d)",
        text, re.IGNORECASE)]
    found += [(int(y), 1, 1) for y in re.findall(
        r"\b(?:checked|verified|updated|as of)\s+(?:in\s+)?(\d{4})(?!\d)",
        text, re.IGNORECASE)]
    # A quarter, season or part of a year is a date at that
    # precision: "checked Q1 2027", "checked early 2027" and
    # "checked spring 2027" printed a future check every
    # month-and-year spelling was refused for. Each stands at
    # its first month, like the month-year forms above.
    found += [(int(y), (int(q) - 1) * 3 + 1, 1) for q, y in re.findall(
        r"\bQ([1-4])\s+(\d{4})(?!\d)", text, re.IGNORECASE)]
    found += [(int(y), (int(q) - 1) * 3 + 1, 1) for y, q in re.findall(
        r"(?<!\d)(\d{4})\s+Q([1-4])\b", text, re.IGNORECASE)]
    part_month = {"early": 1, "spring": 3, "mid": 6, "summer": 6,
                  "autumn": 9, "fall": 9, "late": 10, "winter": 12}
    found += [(int(y), part_month[part.lower()], 1) for part, y in re.findall(
        r"\b(early|mid|late|spring|summer|autumn|fall|winter)\s+(\d{4})(?!\d)",
        text, re.IGNORECASE)]
    # A relative day cannot be proved from the file whenever it
    # renders: "checked tomorrow", "checked next week" and
    # "last checked today" printed a check dated by the reader's
    # calendar, not the board's stamp. The explicit date is the
    # honest spelling, so the relative one is refused outright.
    # The past spellings are the same claim going stale in
    # place: "checked last week", "checked this month",
    # "checked recently" and "checked a week ago" printed
    # beside the stamp the future forms were refused for.
    if re.search(
            r"\b(?:checked|verified|updated|as of)\s+(?:on\s+)?"
            r"(?:today|yesterday|tomorrow|recently|"
            r"(?:next|last|this)\s+(?:week|month|year|"
            r"monday|tuesday|wednesday|thursday|friday|saturday|sunday)|"
            r"in\s+(?:a|an|\d+)\s+(?:days?|weeks?|months?|years?)|"
            r"(?:a|an|\d+)\s+(?:days?|weeks?|months?|years?)\s+ago)\b",
            text, re.IGNORECASE):
        fail(f"{p['name']} carries a relative check date; "
             "write the explicit date instead")
    for year, month, day in found:
        try:
            checked = datetime.date(year, month, day)
        except ValueError:
            fail(f"{p['name']} carries a date that never existed: {year}-{month:02d}-{day:02d}")
        if checked > updated_date:
            fail(f"{p['name']} was checked {checked} after the board was updated {updated_date}")
        if checked < datetime.date(2000, 1, 1):
            fail(f"{p['name']} was checked {checked}, before the projects it describes")

rows = ""
# No tall minimum: six rows ended at y=324 on a 410 board,
# leaving 86px of empty board under the last row.
board_h = 104 + max(0, len(projects) - 1) * 44 + 36
for i, p in enumerate(projects):
    y = 104 + i * 44
    rows += (f'<circle cx="42" cy="{y-6}" r="6" fill="#c9a227"/>'
             f'<text x="62" y="{y}" fill="#f5efe0" font-size="19" font-weight="700">{esc(p["name"])}</text>'
             f'<text x="330" y="{y}" fill="#b8c4b0" font-size="15">{esc(p["proof"])}</text>')
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{board_h}" viewBox="0 0 900 {board_h}">'
       f'<rect width="900" height="{board_h}" rx="18" fill="#0b1510"/>'
       f'<text x="36" y="42" fill="#c9a227" font-size="15" letter-spacing="3">RECEIPTS, NOT CLAIMS</text>'
       f'<text x="36" y="68" fill="#f5efe0" font-size="13">Proof board · updated {esc(updated)} · dated rows keep their own dates</text>'
       f'{rows}</svg>')
bars = ""
for i, r in enumerate(shopfront):
    y = 96 + i * 52
    score = r["score"]
    w = int(score * 4.2)
    bars += (f'<text x="36" y="{y}" fill="#f5efe0" font-size="16">{esc(r["repo"])}</text>'
             f'<rect x="300" y="{y-16}" width="420" height="18" rx="9" fill="#223328"/>'
             f'<rect x="300" y="{y-16}" width="{w}" height="18" rx="9" fill="#c9a227"/>'
             f'<text x="735" y="{y}" fill="#c9a227" font-size="17" font-weight="700">{score}/100</text>')
shop_h = 96 + max(0, len(shopfront) - 1) * 52 + 36
# The proof board stamps its updated date in the image; this
# board did not, so its scores cropped alone were undated.
svg2 = (f'<svg xmlns="http://www.w3.org/2000/svg" width="820" height="{shop_h}" viewBox="0 0 820 {shop_h}">'
        f'<rect width="820" height="{shop_h}" rx="18" fill="#0b1510"/>'
        f'<text x="36" y="40" fill="#c9a227" font-size="15" letter-spacing="3">SHOPFRONT SCORES — LINTED BY MY OWN TOOL</text>'
        f'<text x="36" y="64" fill="#f5efe0" font-size="13">Self-check scores · updated {esc(updated)} · recheck a repo before quoting its score</text>'
        f'{bars}</svg>')
(root / "assets/proof-board.svg").write_text(svg)
(root / "assets/shopfront.svg").write_text(svg2)
print("rendered")

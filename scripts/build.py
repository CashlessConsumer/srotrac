#!/usr/bin/env python3
"""Build SROTrac member datasets.

Sources (data/raw/):
  - face_membership.html : https://faceofindia.org/membership/
  - AMFI members tab (JS; agent-browser capture), Life Insurance Council roster,
    GI Council members page (2026-09-26 captures in data/raw/),
  - uff_home.html        : https://unifiedfintech.in/  (member logo wall)
  - srpa_home.html       : https://srpa.org.in/  (partner logo wall)

Outputs (data/):
  - face_members.csv, uff_members.csv, srpa_members.csv,
    sros.csv, srotrac.duckdb, docs/members.md
"""
import csv
import re
import html
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data"

SECTION_LABELS = {
    "A structured channel for engagement with regulators and government",
    "Participation in working groups, forums, and consultations",
    "Access to advisories, guidance notes, standards-related work, and practical resources",
    "Member meetings, webinars, roundtables, and thematic discussions",
    "Research, insights, and practical knowledge-sharing",
    "Opportunities for collaboration, visibility, and ecosystem engagement",
    "A trusted platform for collective industry representation",
    "Stronger connections across FinTech, infrastructure, policy, and partner networks",
    "Eligibility",
    "How Members Engage",
    "Annual Membership Fee",
    "Instagram",
    "LinkedIn",
    "Twitter",
    "facebook",
    "logo",
}


def parse_face():
    h = (RAW / "face_membership.html").read_text(encoding="utf-8", errors="ignore")
    i = h.find("Our Members")
    seg = h[i:] if i > 0 else h
    pairs = re.findall(
        r'(?:<a[^>]*href="([^"]*)"[^>]*>\s*)?<img[^>]*alt="([^"]+)"[^>]*>', seg
    )
    rows, seen = [], set()
    for href, alt in pairs:
        alt = html.unescape(alt).strip()
        if not alt or alt in SECTION_LABELS or alt in seen:
            continue
        seen.add(alt)
        rows.append({"sro": "FACE", "member_name": alt,
                     "website": href.strip(), "member_type": "member"})
    return rows


# UFF logo filename -> canonical member name (logo wall has many generic filenames)
UFF_NAME = {
    "AXIO-2.png": "Axio", "INDIALENDS-2.png": "IndiaLends", "INDIFI-2.png": "Indifi",
    "LENDINGKART-2.png": "Lendingkart", "MONEYVIEW.png": "Moneyview",
    "NEO-GROWTH.png": "NeoGrowth", "finbox.png": "FinBox", "KREDIT.png": "KreditBee",
    "Navi.png": "Navi", "UNI.png": "Uni", "Yubi.png": "Yubi", "CAPRI.png": "Capri Loans",
    "IGNOSIS.png": "iGnosis", "lendingkart.png": "PayU Finance", "Signzy-1.png": "Signzy",
    "avanse.png": "Avanse", "KINARA.png": "Kinara Capital", "TRUE-BALANCE.png": "True Balance",
    "Advance.ai_.png": "Advance.ai", "117.png": "AuthBridge", "116.png": "Bank of Baroda",
    "BUREAU.png": "Bureau", "112.png": "Credit Saison", "Decentro.webp": "Decentro",
    "110.png": "Eko", "109.png": "Experian", "106.png": "Fi Money", "104.png": "Finpedia",
    "HYPERVERGE.png": "HyperVerge", "IIFL.png": "IIFL", "ISPIRT.png": "iSPIRT",
    "MOBIKWIK.png": "MobiKwik", "NELITO.png": "Nelito", "NEOKRED.png": "NeoKred",
    "NORTHERN-ARC.png": "Northern Arc", "PERFIOS.png": "Perfios", "PROTIUM.png": "Protium",
    "RAPIDRUPEE.png": "RapidRupee", "RBL.png": "RBL Bank", "SAAFE.png": "Saafe",
    "SCOREME.png": "ScoreMe", "zaggle.png": "Zaggle", "KHAITAN.png": "Khaitan & Co",
    "KPMG.png": "KPMG", "BDO.png": "BDO", "logo-bpj-horizont-01.png": "BPJ N BFC",
    "bharat-nxt.png": "BharatNXT", "BSFG.png": "BSFG Finance", "Clari5.png": "Clari5",
    "2-3.png": "PaySprint", "WhatsApp-Image-2025-03-26-at-2.06.58-PM.webp": "Cyber Ambassador",
    "Deleverage-1.svg": "Deleverage", "Entitled.png": "Entitled", "Fame-Score.png": "FameScore",
    "Fundfina.png": "Fundfina", "up-182x55.jpg": "GetKosh", "frog8.png": "Frog8",
    "lucidledger.png": "Lucid Ledger", "Mimo.png": "MiMo IQ", "My-Paisaa-2.png": "MyPaisaa",
    "Rezolv.svg": "Rezolve.ai", "capitabel.png": "Capitabel",
    "DMI-Logo-CYMK.ai-182-x-55-px.png": "NBFC Advisor", "128-1.png": "Achiievers Finance",
    "APOLLO.png": "Apollo Finvest", "Asipre-upi.webp": "Aspire", "bharatpe_logo.png": "BharatPe",
    "BRANCH.png": "Branch", "BUENO.png": "Bueno Finance", "CADRE.png": "CADRE",
    "CARS24.png": "CARS24", "117-1.png": "Chinmay Finlease", "CRED.webp": "CRED",
    "CREDITT.png": "Creditt", "CREDIT-SEA.png": "CreditSea", "128.png": "DMI Finance",
    "ECOFIN.png": "Ecofin Services", "EDUVANZ.png": "Eduvanz", "EZFINANZ.png": "Ezfinanz",
    "FINOVA.png": "Finova", "FLEXI-LAONS.png": "FlexiLoans", "GROMOR.png": "Gromor",
    "INCRED.png": "InCred", "132.png": "IndiaGold", "LENDING-PLATE.png": "LendingPlate",
    "LIGHT-2.png": "Light Microfinance", "LOANEY.png": "Loaney", "FREO.png": "Freo",
    "MONEY.png": "Moneyloji", "133.png": "Muthoot Fincorp", "niro.png": "Niro",
    "NIYOGIN.png": "Niyogin", "ok.png": "OKCredit", "OXYZO.png": "Oxyzo",
    "PAISABAZAAR.png": "Paisabazaar", "rubik.png": "PayRupik", "PAYTM.png": "Paytm",
    "PROGCAP.png": "Progcap", "QUADRILLION.png": "Quadrillion Finance", "REVFIN.png": "Revfin",
    "SALARY-DAY.png": "SalaryDay", "SHUBH-LOAN.png": "Shubh Loans", "SMART-COIN.png": "SmartCoin",
    "SMC-FINANCE.png": "SMC Finance", "SPICE-MONEY.png": "Spice Money", "TALA.png": "Tala",
    "TEZZRACT.png": "Tezz Capital", "UDAAN.png": "Udaan", "UGRO.png": "UGRO Capital",
    "VIABHAV.png": "Vaibhav Vyapaar", "VIVIFI.png": "Vivifi", "voxomos.ai_-1-165x53.png": "Voxomos",
    "WERIZE-165x53.png": "WeRize", "ZETA-165x53.png": "Zeta", "CRIF-165x53.png": "CRIF High Mark",
    "swipeloan-165x53.png": "SwipeLoan", "108.png": "EY", "DRN-Legal.png": "DRN Legal",
    "LEXIS.png": "LexisNexis Risk", "TELESIGN.png": "TeleSign", "GETVANTAGE.png": "GetVantage",
}

# UFF associate (service-provider / advisory / bank-side) members
UFF_ASSOCIATE = {
    "KPMG", "BDO", "EY", "Khaitan & Co", "DRN Legal", "LexisNexis Risk", "TeleSign",
    "CRIF High Mark", "Bureau", "Clari5", "iSPIRT", "Bank of Baroda", "RBL Bank",
    "Nelito", "Signzy", "Voxomos", "Cyber Ambassador", "NBFC Advisor",
}


def parse_uff():
    h = (RAW / "uff_home.html").read_text(encoding="utf-8", errors="ignore")
    blocks = re.findall(r"wd-gallery-item.*?</div>", h, flags=re.S)
    rows, seen = [], set()
    for b in blocks:
        img = re.search(r'src="([^"]+\.(?:png|jpg|jpeg|webp|svg))"', b)
        href = re.search(r'href="([^"]+)"', b)
        if not img:
            continue
        fn = img.group(1).split("/")[-1]
        if fn not in UFF_NAME:
            continue  # event photos / unnamed tiles
        url = href.group(1).strip() if href else ""
        if url.startswith("http://unifiedfintech.in") or url == "#":
            url = ""
        name = UFF_NAME[fn]
        if name in seen:
            continue
        seen.add(name)
        rows.append({
            "sro": "UFF",
            "member_name": name,
            "website": url,
            "member_type": "associate" if name in UFF_ASSOCIATE else "member",
            "logo_file": fn,
        })
    return rows


# SRPA partner logo wall (srpa.org.in). Filenames are truncated; names decoded
# from the logo images themselves (see docs/members.md caveats).
SRPA_MEMBERS = [
    ("BillDesk", "bill.jpg", "https://www.billdesk.com"),
    ("CRED", "cred.jpg", "https://cred.club"),
    ("Euronet", "euro.jpg", "https://www.euronetworldwide.com"),
    ("Infibeam Avenues", "infi.jpg", "https://www.infibeam.com"),
    ("In-Solutions Global (ISG)", "isg.jpg", "https://insolutionsglobal.com"),
    ("MobiKwik", "mob.jpg", "https://www.mobikwik.com"),
    ("Mswipe", "mswipe.jpg", "https://www.mswipe.com"),
    ("Concerto Software & Systems", "oncerto.jpg", ""),
    ("Open", "open.jpg", "https://open.money"),
    ("OxyMoney", "oxy.jpg", "https://www.oxymoney.com"),
    ("PayGlocal", "pay.jpg", "https://payglocal.com"),
    ("PayWorld", "payword.jpg", "https://www.payworldindia.com"),
    ("PhonePe", "phonepay.jpg", "https://www.phonepe.com"),
    ("Razorpay", "razor.jpg", "https://razorpay.com"),
    ("SabPaisa", "sab.jpg", "https://sabpaisa.com"),
    ("Spice Money", "spice.jpg", "https://www.spicemoney.com"),
    ("Unimoni", "uni.jpg", "https://www.unimoni.com"),
    ("Zokudo", "zok.jpg", "https://www.zokudo.com"),
]


def parse_srpa():
    h = (RAW / "srpa_home.html").read_text(encoding="utf-8", errors="ignore")
    present = set(re.findall(r'partner/([^"\')\s]+\.jpg)', h))
    rows = []
    for name, fn, url in SRPA_MEMBERS:
        if fn not in present:
            continue  # logo no longer on the live page
        rows.append({"sro": "SRPA", "member_name": name, "website": url,
                     "member_type": "member", "logo_file": fn})
    return rows


def clean_logo_name(fn):
    """Derive a member name from a logo filename: strip ext, region prefixes, numerics."""
    n = fn.rsplit(".", 1)[0]
    n = re.sub(r"[-_](?:North|South|East|West|Central)$", "", n, flags=re.I)
    n = re.sub(r"^\d+[.\-]\d*[-_]?", "", n)
    n = re.sub(r"[_-]+", " ", n).strip()
    return n.title() if n and not re.fullmatch(r"[\d ]+", n) else ""


def parse_mfin():
    """Parse MFIN member logo wall (region carousels tab01-tab05)."""
    src = RAW / "mfin_members.html"
    if not src.exists():
        return []
    h = src.read_text(encoding="utf-8", errors="ignore")
    rows, seen = [], set()
    for tab in ["tab01", "tab02", "tab03", "tab04", "tab05"]:
        i = h.find(f'id="{tab}"')
        if i < 0:
            continue
        j = h.find(f'id="tab0', i + 10)
        seg = h[i:j if j > 0 else i + 200000]
        for m in re.finditer(r'<a href="([^"]+)"[^>]*>\s*<img src="[^"]*/([^"/]+)"', seg):
            u, fn = m.group(1).strip(), m.group(2)
            if fn.lower() in seen or u in ("#", "#0"):
                continue
            seen.add(fn.lower())
            name = NAME_MAP_MFIN.get(fn.lower()) or clean_logo_name(fn)
            rows.append({"sro": "MFIN", "member_name": name, "website": u,
                         "member_type": "member", "logo_file": fn})
    return rows



def parse_fedai():
    """Parse FEDAI member tables (bank name + LEI, grouped by category)."""
    src = RAW / "fedai_members.html"
    if not src.exists():
        return []
    h = src.read_text(encoding="utf-8", errors="ignore")
    rows, seen = [], set()
    # sections: Public Sector Banks / Foreign Banks / Private Sector Banks / Co-Operative...
    for m in re.finditer(r"<tr[^>]*>(.*?)</tr>", h, flags=re.S):
        cells = [re.sub(r"<[^>]+>", "", c) for c in re.findall(r"<td[^>]*>(.*?)</td>", m.group(1), flags=re.S)]
        cells = [re.sub(r"\s+", " ", c).strip() for c in cells]
        if len(cells) < 2:
            continue
        # find slno + name + optional lei
        name = None
        lei = ""
        for idx, c in enumerate(cells):
            if re.fullmatch(r"\d{1,3}", c) and idx + 1 < len(cells) and len(cells[idx + 1]) > 2:
                name = cells[idx + 1]
                if idx + 2 < len(cells) and re.fullmatch(r"[A-Z0-9]{10,}", cells[idx + 2].replace(" ", "")):
                    lei = cells[idx + 2].replace(" ", "")
                break
        if not name:
            continue
        name = re.sub(r"\s*[-\u2013]?\s*\"Surrender of AD.*$", "", name).strip(" -")
        if name.lower() in seen or len(name) < 3:
            continue
        seen.add(name.lower())
        rows.append({"sro": "FEDAI", "member_name": name, "website": "",
                     "member_type": "member", "lei": lei})
    return rows

NAME_MAP_MFIN = {
    "fccl - iti vikas logo.jpg": "ITI Vikas (FCCL)",
    "bwda.jpg": "BWDA Finance",
    "vikas.png": "ITI Vikas Trust",
    "smfg.png": "SMFG India Credit",
    "advertising-finance-pvt-ltd-west.jpg": "Avanti Finance",
    "fincare.jpg": "Fincare Small Finance Bank",
    "avanti.png": "Avanti Finance",
    "axis_bank.jpg": "Axis Bank",
    "yes_bank.png": "Yes Bank",
    "hdfc-bank-logo.png": "HDFC Bank",
    "icici_bank.png": "ICICI Bank",
    "idfc_first_bharat.jpg": "IDFC First Bank",
    "l&t-1.jpg": "L&T Finance",
    "rbl_apno_ka_bank.jpg": "RBL Bank",
    "indusind_bank.jpg": "IndusInd Bank",
    "unity logo.jpg": "Unity Small Finance Bank",
    "au sfb.jpg": "AU Small Finance Bank",
    "utkarsh.png": "Utkarsh SFB",
    "bandhan.jpeg": "Bandhan Bank",
    "jana.jpg": "Jana SFB",
    "esaf.png": "ESAF SFB",
    "equitas.png": "Equitas SFB",
    "ujjivan.jpg": "Ujjivan SFB",
    "suryoday.png": "Suryoday SFB",
    "sib.jpg": "South Indian Bank",
    "bajaj_1200x1200px-01.jpg": "Bajaj Finance",
    "tatacapital.png": "Tata Capital",
    "piramal finance-01.jpg": "Piramal Enterprises",
    "northernarc.png": "Northern Arc Capital",
    "creditaccess_grameen_ltd.jpg": "CreditAccess Grameen",
    "chaitanya.jpg": "Navi (Chaitanya India Fin)",
    "growing-opp.jpg": "Grameen Koota (Growing Opportunity)",
    "swarna.jpeg": "Sarwadi (Swarna)",
    "sarwana.jpeg": "Sarwadi",
    "sarala.png": "Sarala (Adikar?)",
    "adhikar.jpg": "Adhikar Microfinance",
    "light.jpg": "Light Microfinance",
    "svatantra.jpg": "Svatantra Microfin",
    "hindustan_micro.jpg": "Hindusthan Microfinance",
    "unnatti finserv pvt ltd logo.png": "Unnati Microfinance",
    "m_power.jpg": "M Power Microfinance",
    "satin.jpg": "Satin Creditcare",
    "vrukhsha.jpg": "Vrukhsha Microfin",
    "asirvad_microfinance.png": "Asirvad Microfinance",
    "dvara.png": "Dvara KGFS",
    "muthoot.jpg": "Muthoot Microfin",
    "share.jpg": "Share Microfin (Mera Money)",
    "spandana.jpg": "Spandana Sphoorty",
    "samasta.png": "Samasta Microfinance",
    "inditrade.jpg": "Inditrade Capital",
    "msm-microfinance-pvt-ltd-south.jpg": "MSM Microfinance",
    "kpb.jpg": "K P Microfin",
    "gsms logo.png": "Grameen Shakti",
    "adi_chitragupta.png": "Adi Chitragupta Finance",
    "annapurna.png": "Annapurna Finance",
    "annapurna.jpg": "Annapurna Finance",
    "annapurna.JPG": "Annapurna Finance",
    "asai_logo.jpg": "ASA India",
    "gu_finance.png": "GU Finance",
    "jagran.png": "Jagaran Microfin",
    "janakalyan.jpg": "Janakalyan Financial Services",
    "saija.jpg": "Saija Finance",
    "nightingale.jpg": "Nightingale Finvest",
    "savi.jpg": "Save Microfinance (Savi)",
    "unacco-finance-pvt-ltd-east.jpg": "Unacco Finance",
    "vector_finance.png": "Vector Finance",
    "vfs.jpg": "VFSC Capital",
    "aviral-finance-private.png": "Aviral Finance",
    "agora.JPG": "AMIL (Agora)",
    "centrum-microcredit-pvt-ltd.jpg": "Centrum Microcredit",
    "finofinance.png": "Fino Finance",
    "namra.png": "Namra Finance",
    "svasti.jpg": "Svasti Microfinance",
    "lolc_logo.png": "LOLC (India)",
    "radhya.jpg": "Radhya Financing",
    "arth.png": "Arth",
    "margdarshak-financial-services-ltd-north.jpg": "Margdarshak Financial Services",
    "mitrata.png": "Mitrata Inclusive Financial Services",
    "samavesh.jpg": "Samavesh MFI",
    "satya.png": "Satya Microcapital",
    "djt microfinance secondary logo (full).png": "DJT Finserv",
    "midland microfin-1.jpg": "Midland Microfin",
    "belstar.jpeg": "Belstar Microfinance",
    "vaya.jpg": "Vaya Finserv",
    "srifin.jpg": "Srifin Credit",
    "southindiafinvest.png": "South India Finvest",
    "magentafinance": "Magenta Finance",
    "magenta.jpg": "Magenta Finance",
    "fusion.jpg": "Fusion Microfinance",
    "fusion.JPG": "Fusion Microfinance",
    "arohan.jpg": "Arohan Financial Services",
    "vrukhsha.jpg": "Vruksha Microfin",
}


SROS = [
    {
        "sro_id": "face", "regulator": "RBI", "name": "Fintech Association for Consumer Empowerment",
        "abbr": "FACE", "website": "https://faceofindia.org",
        "nlp_site": "https://faceofindia.org/membership/",
        "recognition": "RBI-recognised SRO-FT (first)",
        "recognised_date": "2024-08-28", "status": "active", "sector": "fintech",
    },
    {
        "sro_id": "uff", "regulator": "RBI", "name": "Unified Fintech Forum",
        "abbr": "UFF", "website": "https://unifiedfintech.in",
        "nlp_site": "https://unifiedfintech.in/members-network/",
        "recognition": "RBI-recognised SRO-FT (second); rebranded from DLAI (Apr 2025)",
        "recognised_date": "2026-09-10", "status": "active", "sector": "fintech",
    },
    {
        "sro_id": "srpa", "regulator": "RBI", "name": "Self-Regulated PSO Association",
        "abbr": "SRPA", "website": "https://srpa.org.in",
        "nlp_site": "https://srpa.org.in/",
        "recognition": "RBI-recognised SRO for Payment System Operators (not a fintech SRO-FT); tracked for context",
        "recognised_date": "2025-11-11", "status": "related", "sector": "pso",
    },
    {
        "sro_id": "fidc", "regulator": "RBI", "name": "Finance Industry Development Council",
        "abbr": "FIDC", "website": "https://www.fidcindia.org.in",
        "nlp_site": "https://www.fidcindia.org.in/membership-details/",
        "recognition": "RBI-recognised SRO for NBFCs (not a fintech SRO-FT); tracked for context",
        "recognised_date": "2025-10-03", "status": "related", "sector": "nbfc",
    },
    {
        "sro_id": "mfin", "regulator": "RBI", "name": "Microfinance Institutions Network",
        "abbr": "MFIN", "website": "https://mfinindia.org",
        "nlp_site": "https://mfinindia.org/members",
        "recognition": "RBI-recognised SRO for NBFC-MFIs (first; RBI letter dated 16 Jun 2014)",
        "recognised_date": "2014-06-16", "status": "active", "sector": "microfinance",
    },
    {
        "sro_id": "sadhan", "regulator": "RBI", "name": "Sa-Dhan",
        "abbr": "Sa-Dhan", "website": "https://www.sa-dhan.net",
        "nlp_site": "https://www.sa-dhan.net/what-we-do/sro/",
        "recognition": "RBI-recognised SRO for NBFC-MFIs (second; Mar 2015)",
        "recognised_date": "2015-03-11", "status": "active", "sector": "microfinance",
    },
    {
        "sro_id": "fedai", "regulator": "RBI", "name": "Foreign Exchange Dealers' Association of India",
        "abbr": "FEDAI", "website": "https://www.fedai.org.in",
        "nlp_site": "https://www.fedai.org.in/Default.aspx",
        "recognition": "RBI-recognised SRO for all Authorised Dealers in foreign exchange (Omnibus framework; 1-yr transition to Jan 2027)",
        "recognised_date": "2026-01-14", "status": "active", "sector": "forex",
    },
    {
        "sro_id": "sahamati", "regulator": "RBI", "name": "Sahamati",
        "abbr": "Sahamati", "website": "https://sahamati.org.in",
        "nlp_site": "https://sahamati.org.in/current-re-members/",
        "recognition": "RBI-recognised SRO for the Account Aggregator (AA) ecosystem (5 Jun 2026)",
        "recognised_date": "2026-06-05", "status": "active", "sector": "account aggregator / open finance",
    },
    {
        "sro_id": "fimmda", "regulator": "RBI", "name": "Fixed Income Money Market and Derivatives Association of India",
        "abbr": "FIMMDA", "website": "https://www.fimmda.org",
        "nlp_site": "https://www.fimmda.org/UploadPopupPageFiles/MembersList_8May2025.pdf",
        "recognition": "RBI-recognised SRO in financial markets (first; under the Aug 2024 financial-markets SRO framework; RBI PR 2025-2026/274)",
        "recognised_date": "2025-05-07", "status": "active", "sector": "financial markets (fixed income / money market / derivatives)",
    },    {
        "sro_id": "basl", "regulator": "SEBI",
        "name": "BSE Administration and Supervision Ltd", "abbr": "BASL",
        "website": "https://www.basl.in", "nlp_site": "",
        "recognition": "SEBI-recognised IAASB for investment advisers (3 years from 1 Jun 2021); designated IAASB + RAASB under SEBI's 2024 supervision framework (circular 16 May 2024, effective 25 Jul 2024)",
        "recognised_date": "2021-06-01", "status": "active", "sector": "investment advisers (IAASB) + research analysts (RAASB)",
    },
    {
        "sro_id": "aibi", "regulator": "SEBI",
        "name": "Association of Investment Bankers of India", "abbr": "AIBI",
        "website": "https://aibi.org.in", "nlp_site": "https://aibi.org.in/member.asp",
        "recognition": "SEBI recognition recorded since AR 1997-98 ('granted recognition to set up professional standards...'; as AMBI, renamed AIBI)",
        "recognised_date": "1997-98", "status": "active", "sector": "merchant bankers / investment banks",
    },
    {
        "sro_id": "lic", "regulator": "IRDAI",
        "name": "Life Insurance Council", "abbr": "LI Council",
        "website": "http://www.lifeinscouncil.org", "nlp_site": "http://www.lifeinscouncil.org/consumers/ListOfCompanies",
        "recognition": "Statutory self-regulatory council under s.64C of the Insurance Act, 1938",
        "recognised_date": "statutory (1938 Act s.64C)", "status": "active", "sector": "life insurers",
    },
    {
        "sro_id": "gic", "regulator": "IRDAI",
        "name": "General Insurance Council", "abbr": "GI Council",
        "website": "https://www.gicouncil.in", "nlp_site": "https://www.gicouncil.in/members-of-gi-council/",
        "recognition": "Statutory self-regulatory council under s.64C of the Insurance Act, 1938",
        "recognised_date": "statutory (1938 Act s.64C)", "status": "active", "sector": "general + health insurers and reinsurers",
    },
    {
        "sro_id": "iiipi", "regulator": "IBBI",
        "name": "Indian Institute of Insolvency Professionals of ICAI", "abbr": "IIIPI",
        "website": "https://www.iiipicai.in", "nlp_site": "",
        "recognition": "First IBBI-registered insolvency professional agency (FY 2016-17; reg. IBBI/IPA/16-17/01)",
        "recognised_date": "2016-17", "status": "active", "sector": "insolvency professionals (ICAI arm)",
    },
    {
        "sro_id": "icsiip", "regulator": "IBBI",
        "name": "ICSI Institute of Insolvency Professionals", "abbr": "ICSI IIP",
        "website": "https://www.icsiiip.in", "nlp_site": "",
        "recognition": "IBBI-registered insolvency professional agency (FY 2016-17; reg. IBBI/IPA/16-17/02)",
        "recognised_date": "2016-17", "status": "active", "sector": "insolvency professionals (ICSI arm)",
    },
    {
        "sro_id": "ipaicmai", "regulator": "IBBI",
        "name": "Insolvency Professional Agency of the Institute of Cost Accountants of India", "abbr": "IPA ICMAI",
        "website": "https://www.ipaicmai.in", "nlp_site": "",
        "recognition": "IBBI-registered insolvency professional agency (FY 2016-17; reg. IBBI/IPA/16-17/03)",
        "recognised_date": "2016-17", "status": "active", "sector": "insolvency professionals (ICMAI arm)",
    },
    {
        "sro_id": "amfi", "regulator": "SEBI",
        "name": "Association of Mutual Funds in India", "abbr": "AMFI",
        "website": "https://www.amfiindia.com", "nlp_site": "https://www.amfiindia.com/aboutamfi (Members tab)",
        "recognition": "Industry association (est. 1995) with self-regulatory codes — never recognised by SEBI as an SRO; tracked for context",
        "recognised_date": "1995 (association)", "status": "context", "sector": "mutual funds",
    },
    {
        "sro_id": "anmi", "regulator": "SEBI",
        "name": "Association of National Exchanges Members of India", "abbr": "ANMI",
        "website": "https://anmi.in", "nlp_site": "",
        "recognition": "Industry body (est. 1996, ~900 trading members) — has publicly sought SRO status; not recognised; tracked for context",
        "recognised_date": "1996 (association)", "status": "context", "sector": "stock brokers",
    },
]

# SROs whose full member roster is not published on the public site.
NO_ROSTER = {
    "Sa-Dhan": "No public member directory on sa-dhan.net. Sa-Dhan is a broad network "
               "(claims 200+ institutions incl. MFIs, banks, SFBs); membership data is "
               "published via its Bharat Microfinance Report / portal, not a webpage.",
    "FIDC": "No public member roster. The 'list of NBFCs' page is RBI registration "
            "lists by scale/type, not FIDC's own membership. FIDC claims ~400 members "
            "in press material; roster available only via annual report / on request.",
    "BASL": "No public roster page. Membership is derived from SEBI registers: every "
            "SEBI-registered investment adviser is deemed enlisted with BASL (IAASB), and "
            "research analysts with BSE/BASL as RAASB under the 2024 supervision framework.",
    "AIBI": "No public roster. aibi.org.in states 109 members; membership requires a valid "
            "SEBI merchant-banking licence; the list is member-only.",
    "IIIPI": "No simple roster page. Registered insolvency professionals and entities are "
             "searchable on the agency's site and in IBBI's registers.",
    "ICSI IIP": "No simple roster page. Registered insolvency professionals and entities are "
                "searchable on the agency's site and in IBBI's registers.",
    "IPA ICMAI": "No simple roster page. Registered insolvency professionals and entities are "
                 "searchable on the agency's site and in IBBI's registers.",
    "ANMI": "No public roster; the site advertises ~900 trading members without publishing a list.",
}


def write_members_md(rosters, sros):
    """Render docs/members.md from the parsed rosters."""
    from datetime import date
    today = date.today().isoformat()
    all_rows = [r for rows in rosters.values() for r in rows]
    names = {}
    for r in all_rows:
        names.setdefault(r["member_name"], set()).add(r["sro"])
    shared = {n: v for n, v in names.items() if len(v) > 1}

    lines = [
        "# SROTrac — Member Listings",
        "",
        "_Generated by `scripts/build.py` from `data/*.csv`. Do not hand-edit._",
        "",
        "India's recognised self-regulatory organisations across four financial regulators. "
        "**RBI (9):** FACE and UFF (SRO-FTs), SRPA (PSOs), FIDC (NBFCs), MFIN and Sa-Dhan "
        "(NBFC-MFIs), FEDAI (forex ADs), Sahamati (account aggregators), FIMMDA (fixed income). "
        "**SEBI (2):** BASL (investment advisers + research analysts) and AIBI (merchant "
        "bankers). **IRDAI (2, statutory under s.64C):** the Life Insurance Council and the "
        "General Insurance Council. **IBBI (3):** the insolvency professional agencies of ICAI, "
        "ICSI and ICMAI. Context-only (not recognised): AMFI (mutual funds) and ANMI (brokers). "
        "BASL, AIBI and the three IPAs publish no member roster.",
        "",
        "## Totals",
        "",
        "| SRO | Sector | Status | Members captured |",
        "|-----|--------|--------|------------------|",
    ]
    for s in sros:
        rows = rosters.get(s["abbr"], [])
        n = len(rows) if rows else ("not published" if s["abbr"] in NO_ROSTER else "0")
        lines.append(f"| {s['abbr']} | {s['sector']} | {s['status']} | {n} |")
    lines += [""]

    if shared:
        lines += ["## Organisations in more than one SRO", ""]
        for n, v in sorted(shared.items()):
            lines.append(f"- {n} — {', '.join(sorted(v))}")
        lines += [""]

    for abbr, rows in rosters.items():
        if not rows:
            if abbr in NO_ROSTER:
                lines += [f"## {abbr} — members", "", NO_ROSTER[abbr], ""]
            continue
        lines += [f"## {abbr} — {len(rows)} members", "",
                  "| # | Member | Website | Type |", "|---|--------|---------|------|"]
        for i, r in enumerate(rows, 1):
            lines.append(f"| {i} | {r['member_name']} | {r['website']} | {r['member_type']} |")
        lines.append("")

    lines += [
        "## Caveats",
        "",
        "- FACE publicly claims **200+ fintech members** in press material, but its "
        "`/membership/` page renders only the logos captured above. The published "
        "roster is a subset of the claimed membership.",
        "- UFF `member_type` is heuristic (vendors/consultancies/bureaus tagged `associate`).",
        "- SRPA partner names were decoded from logo images; filenames are truncated "
        "abbreviations, and the site does not link partners to their sites.",
        "- These are marketing pages, not filings. Treat rosters as directional.",
        "",
    ]
    (OUT.parent / "docs" / "members.md").write_text("\n".join(lines), encoding="utf-8")


def write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


def parse_sahamati():
    """Sahamati roster: logo-card grid under 'Current RE Members' (name in <p>, url in <a>)."""
    path = RAW / "sahamati_members.html"
    if not path.exists():
        return []
    h = path.read_text(encoding="utf-8", errors="ignore")
    marker = "Current RE Members</h1>"
    if marker in h:
        h = h[h.index(marker):]
    items = re.findall(
        r'<div class="logo-card-item">.*?<a href="([^"]+)".*?'
        r'<div class="logo-card-item-cnt">\s*<p>(.*?)</p>',
        h, re.S)
    seen, rows = set(), []
    for url, name in items:
        name = html.unescape(" ".join(re.sub(r"<[^>]+>", " ", name).split()))
        if len(name) < 4 or name.casefold() in seen:
            continue
        seen.add(name.casefold())
        rows.append({
            "sro": "Sahamati", "member_name": name,
            "website": url.strip(), "member_type": "member", "logo_file": "",
        })
    return rows


def parse_fimmda():
    """FIMMDA roster: member list is a PDF (MembersList_8May2025.pdf), not a web page.

    data/raw/fimmda_members.pdf is the source capture; data/raw/fimmda_members.csv
    is the one-off coordinate-level extraction from it (category column = the PDF's
    own section headers). build.py validates and copies it through.
    """
    path = RAW / "fimmda_members.csv"
    if not path.exists():
        return []
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if not r.get("member_name"):
                continue
            rows.append({
                "sro": "FIMMDA", "member_name": r["member_name"],
                "website": r.get("website", ""), "member_type": r.get("member_type", "member"),
                "category": r.get("category", ""),
            })
    return rows


def parse_roster_csv(sro_abbr, fname):
    """Generic roster reader for data/raw/<fname> (sro_id, member_name, member_type, source_url, captured_on)."""
    path = RAW / fname
    if not path.exists():
        return []
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            name = (r.get("member_name") or "").strip()
            if not name:
                continue
            rows.append({
                "sro": sro_abbr, "member_name": name,
                "website": (r.get("website") or "").strip(),
                "member_type": (r.get("member_type") or "member").strip(),
            })
    return rows


def main():
    face = parse_face()
    uff = parse_uff()
    srpa = parse_srpa()
    mfin = parse_mfin()
    fedai = parse_fedai()
    sahamati = parse_sahamati()
    fimmda = parse_fimmda()
    amfi = parse_roster_csv("AMFI", "amfi_members.csv")
    lic = parse_roster_csv("LI Council", "lic_members.csv")
    gic = parse_roster_csv("GI Council", "gicouncil_members.csv")
    rosters = {"FACE": face, "UFF": uff, "SRPA": srpa, "MFIN": mfin, "FEDAI": fedai,
               "Sahamati": sahamati, "FIMMDA": fimmda, "AMFI": amfi, "LI Council": lic,
               "GI Council": gic}

    write_csv(OUT / "face_members.csv", face, ["sro", "member_name", "website", "member_type"])
    write_csv(OUT / "uff_members.csv", uff, ["sro", "member_name", "website", "member_type", "logo_file"])
    write_csv(OUT / "srpa_members.csv", srpa, ["sro", "member_name", "website", "member_type", "logo_file"])
    write_csv(OUT / "mfin_members.csv", mfin, ["sro", "member_name", "website", "member_type", "logo_file"])
    write_csv(OUT / "fedai_members.csv", fedai, ["sro", "member_name", "website", "member_type", "lei"])
    write_csv(OUT / "sahamati_members.csv", sahamati, ["sro", "member_name", "website", "member_type", "logo_file"])
    write_csv(OUT / "fimmda_members.csv", fimmda, ["sro", "member_name", "website", "member_type", "category"])
    for abbr, rows_ in (("amfi", amfi), ("lic", lic), ("gic", gic)):
        write_csv(OUT / f"{abbr}_members.csv", rows_, ["sro", "member_name", "website", "member_type"])
    write_csv(OUT / "sros.csv", SROS, ["sro_id", "name", "abbr", "website", "nlp_site", "recognition", "recognised_date", "status", "sector", "regulator"])

    db = OUT / "srotrac.duckdb"
    if db.exists():
        db.unlink()
    union = "\n      UNION ALL ".join(
        f"SELECT sro, member_name, website, member_type FROM read_csv_auto('{OUT/f'{k.lower()}_members.csv'}')"
        for k in ["face", "uff", "srpa", "mfin", "fedai", "sahamati", "fimmda", "amfi", "lic", "gic"]
    )
    sql = f"""
    CREATE TABLE sros AS SELECT * FROM read_csv_auto('{OUT/'sros.csv'}');
    CREATE TABLE members AS
      {union};
    """
    subprocess.run(["duckdb", str(db)], input=sql, text=True, check=True)

    write_members_md(rosters, SROS)
    total = sum(len(r) for r in rosters.values())
    print(f"FACE members: {len(face)}")
    print(f"UFF members:  {len(uff)}")
    print(f"SRPA members: {len(srpa)}")
    print(f"FIMMDA members: {len(fimmda)}")
    print(f"Total members: {total}")
    print("Wrote docs/members.md")


if __name__ == "__main__":
    main()

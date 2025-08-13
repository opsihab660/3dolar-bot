import requests
from bs4 import BeautifulSoup
import telebot
from threading import Thread
import time
import random
from datetime import datetime
import re
from telebot import types
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from flask import Flask
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# === Flask App ===
app = Flask(__name__)

@app.route('/')
def index():
    return "Bot is running!"

# === Configuration ===
BASE_URL = "https://livestatspanel.com/"
LOGIN_URL = BASE_URL + "index.php?login=1&lang=EN"
SMS_TODAY_URL = BASE_URL + "index.php?opt=shw_sms_tod&lang=EN"
DETAIL_SMS_URL = BASE_URL + "index.php"

# Get credentials from environment variables
USERNAME = os.environ.get("LIVESTATS_USERNAME")
PASSWORD = os.environ.get("LIVESTATS_PASSWORD")

# === Telegram Configuration ===
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
TELEGRAM_GROUP_IDS = ["-1002582211363"]  # Add your group chat IDs here

CHECK_INTERVAL = 3
IGNORE_INITIAL_DATA = False   # False to skip old messages on first run

def guess_country(number):
    country_map = {
        "1": "🇺🇸 United States / 🇨🇦 Canada",
        "7": "🇷🇺 Russia / 🇰🇿 Kazakhstan",
        "20": "🇪🇬 Egypt",
        "27": "🇿🇦 South Africa",
        "30": "🇬🇷 Greece",
        "31": "🇳🇱 Netherlands",
        "32": "🇧🇪 Belgium",
        "33": "🇫🇷 France",
        "34": "🇪🇸 Spain",
        "36": "🇭🇺 Hungary",
        "39": "🇮🇹 Italy",
        "40": "🇷🇴 Romania",
        "41": "🇨🇭 Switzerland",
        "43": "🇦🇹 Austria",
        "44": "🇬🇧 United Kingdom",
        "45": "🇩🇰 Denmark",
        "46": "🇸🇪 Sweden",
        "47": "🇳🇴 Norway",
        "48": "🇵🇱 Poland",
        "49": "🇩🇪 Germany",
        "51": "🇵🇪 Peru",
        "52": "🇲🇽 Mexico",
        "53": "🇨🇺 Cuba",
        "54": "🇦🇷 Argentina",
        "55": "🇧🇷 Brazil",
        "56": "🇨🇱 Chile",
        "57": "🇨🇴 Colombia",
        "58": "🇻🇪 Venezuela",
        "60": "🇲🇾 Malaysia",
        "61": "🇦🇺 Australia",
        "62": "🇮🇩 Indonesia",
        "63": "🇵🇭 Philippines",
        "64": "🇳🇿 New Zealand",
        "65": "🇸🇬 Singapore",
        "66": "🇹🇭 Thailand",
        "81": "🇯🇵 Japan",
        "82": "🇰🇷 South Korea",
        "84": "🇻🇳 Vietnam",
        "86": "🇨🇳 China",
        "90": "🇹🇷 Turkey",
        "91": "🇮🇳 India",
        "92": "🇵🇰 Pakistan",
        "93": "🇦🇫 Afghanistan",
        "94": "🇱🇰 Sri Lanka",
        "95": "🇲🇲 Myanmar",
        "98": "🇮🇷 Iran",
        "211": "🇸🇸 South Sudan",
        "212": "🇲🇦 Morocco",
        "213": "🇩🇿 Algeria",
        "216": "🇹🇳 Tunisia",
        "218": "🇱🇾 Libya",
        "220": "🇬🇲 Gambia",
        "221": "🇸🇳 Senegal",
        "222": "🇲🇷 Mauritania",
        "223": "🇲🇱 Mali",
        "224": "🇬🇳 Guinea",
        "225": "🇨🇮 Côte d'Ivoire",
        "226": "🇧🇫 Burkina Faso",
        "227": "🇳🇪 Niger",
        "228": "🇹🇬 Togo",
        "229": "🇧🇯 Benin",
        "230": "🇲🇺 Mauritius",
        "231": "🇱🇷 Liberia",
        "232": "🇸🇱 Sierra Leone",
        "233": "🇬🇭 Ghana",
        "234": "🇳🇬 Nigeria",
        "235": "🇹🇩 Chad",
        "236": "🇨🇫 Central African Republic",
        "237": "🇨🇲 Cameroon",
        "238": "🇨🇻 Cape Verde",
        "239": "🇸🇹 Sao Tome & Principe",
        "240": "🇬🇶 Equatorial Guinea",
        "241": "🇬🇦 Gabon",
        "242": "🇨🇬 Republic of the Congo",
        "243": "🇨🇩 DR Congo",
        "244": "🇦🇴 Angola",
        "245": "🇬🇼 Guinea-Bissau",
        "246": "🇮🇴 British Indian Ocean Territory",
        "247": "🇸🇭 Ascension Island",
        "248": "🇸🇨 Seychelles",
        "249": "🇸🇩 Sudan",
        "250": "🇷🇼 Rwanda",
        "251": "🇪🇹 Ethiopia",
        "252": "🇸🇴 Somalia",
        "253": "🇩🇯 Djibouti",
        "254": "🇰🇪 Kenya",
        "255": "🇹🇿 Tanzania",
        "256": "🇺🇬 Uganda",
        "257": "🇧🇮 Burundi",
        "258": "🇲🇿 Mozambique",
        "260": "🇿🇲 Zambia",
        "261": "🇲🇬 Madagascar",
        "262": "🇷🇪 Réunion / Mayotte",
        "263": "🇿🇼 Zimbabwe",
        "264": "🇳🇦 Namibia",
        "265": "🇲🇼 Malawi",
        "266": "🇱🇸 Lesotho",
        "267": "🇧🇼 Botswana",
        "268": "🇸🇿 Eswatini",
        "269": "🇰🇲 Comoros",
        "290": "🇸🇭 Saint Helena",
        "291": "🇪🇷 Eritrea",
        "297": "🇦🇼 Aruba",
        "298": "🇫🇴 Faroe Islands",
        "299": "🇬🇱 Greenland",
        "350": "🇬🇮 Gibraltar",
        "351": "🇵🇹 Portugal",
        "352": "🇱🇺 Luxembourg",
        "353": "🇮🇪 Ireland",
        "354": "🇮🇸 Iceland",
        "355": "🇦🇱 Albania",
        "356": "🇲🇹 Malta",
        "357": "🇨🇾 Cyprus",
        "358": "🇫🇮 Finland",
        "359": "🇧🇬 Bulgaria",
        "370": "🇱🇹 Lithuania",
        "371": "🇱🇻 Latvia",
        "372": "🇪🇪 Estonia",
        "373": "🇲🇩 Moldova",
        "374": "🇦🇲 Armenia",
        "375": "🇧🇾 Belarus",
        "376": "🇦🇩 Andorra",
        "377": "🇲🇨 Monaco",
        "378": "🇸🇲 San Marino",
        "380": "🇺🇦 Ukraine",
        "381": "🇷🇸 Serbia",
        "382": "🇲🇪 Montenegro",
        "383": "🇽🇰 Kosovo",
        "385": "🇭🇷 Croatia",
        "386": "🇸🇮 Slovenia",
        "387": "🇧🇦 Bosnia & Herzegovina",
        "389": "🇲🇰 North Macedonia",
        "420": "🇨🇿 Czech Republic",
        "421": "🇸🇰 Slovakia",
        "423": "🇱🇮 Liechtenstein",
        "500": "🇫🇰 Falkland Islands",
        "501": "🇧🇿 Belize",
        "502": "🇬🇹 Guatemala",
        "503": "🇸🇻 El Salvador",
        "504": "🇭🇳 Honduras",
        "505": "🇳🇮 Nicaragua",
        "506": "🇨🇷 Costa Rica",
        "507": "🇵🇦 Panama",
        "508": "🇵🇲 Saint Pierre & Miquelon",
        "509": "🇭🇹 Haiti",
        "590": "🇬🇵 Guadeloupe",
        "591": "🇧🇴 Bolivia",
        "592": "🇬🇾 Guyana",
        "593": "🇪🇨 Ecuador",
        "594": "🇬🇫 French Guiana",
        "595": "🇵🇾 Paraguay",
        "596": "🇲🇶 Martinique",
        "597": "🇸🇷 Suriname",
        "598": "🇺🇾 Uruguay",
        "599": "🇨🇼 Curaçao",
        "670": "🇹🇱 Timor-Leste",
        "672": "🇨🇽 Christmas Island",
        "673": "🇧🇳 Brunei",
        "674": "🇳🇷 Nauru",
        "675": "🇵🇬 Papua New Guinea",
        "676": "🇹🇴 Tonga",
        "677": "🇸🇧 Solomon Islands",
        "678": "🇻🇺 Vanuatu",
        "679": "🇫🇯 Fiji",
        "680": "🇵🇼 Palau",
        "681": "🇼🇫 Wallis & Futuna",
        "682": "🇨🇰 Cook Islands",
        "683": "🇳🇺 Niue",
        "685": "🇼🇸 Samoa",
        "686": "🇰🇮 Kiribati",
        "687": "🇳🇨 New Caledonia",
        "688": "🇹🇻 Tuvalu",
        "689": "🇵🇫 French Polynesia",
        "690": "🇹🇰 Tokelau",
        "691": "🇫🇲 Micronesia",
        "692": "🇲🇭 Marshall Islands",
        "850": "🇰🇵 North Korea",
        "852": "🇭🇰 Hong Kong",
        "853": "🇲🇴 Macau",
        "855": "🇰🇭 Cambodia",
        "856": "🇱🇦 Laos",
        "880": "🇧🇩 Bangladesh",
        "886": "🇹🇼 Taiwan",
        "960": "🇲🇻 Maldives",
        "961": "🇱🇧 Lebanon",
        "962": "🇯🇴 Jordan",
        "963": "🇸🇾 Syria",
        "964": "🇮🇶 Iraq",
        "965": "🇰🇼 Kuwait",
        "966": "🇸🇦 Saudi Arabia",
        "967": "🇾🇪 Yemen",
        "968": "🇴🇲 Oman",
        "970": "🇵🇸 Palestine",
        "971": "🇦🇪 United Arab Emirates",
        "972": "🇮🇱 Israel",
        "973": "🇧🇭 Bahrain",
        "974": "🇶🇦 Qatar",
        "975": "🇧🇹 Bhutan",
        "976": "🇲🇳 Mongolia",
        "977": "🇳🇵 Nepal",
        "992": "🇹🇯 Tajikistan",
        "993": "🇹🇲 Turkmenistan",
        "994": "🇦🇿 Azerbaijan",
        "995": "🇬🇪 Georgia",
        "996": "🇰🇬 Kyrgyzstan",
        "998": "🇺🇿 Uzbekistan",
    }

    for length in (3, 2, 1):
        prefix = number.lstrip('+')[:length]
        if prefix in country_map:
            return country_map[prefix]
    return "🌍 Unknown"

ISLAMIC_QUOTES = [
    "অবশ্যই ধৈর্যশীলদের পুরস্কার অবশ্যই প্রদান করা হবে। (সূরা আজ-যুমার, আয়াত ১০)।",
    "নিশ্চয় কষ্টের সাথে সহজতাও আছে। (সূরা আশ-শারহ, আয়াত ৬)।",
    "আল্লাহই সর্বোত্তম রিযিক দানকারী। (সূরা আল-জুমআহ, আয়াত ১১)।",
    "আল্লাহ তাঁর ওপর নির্ভরশীলদের ভালোবাসেন। (সূরা আল-ইমরান, আয়াত ১৫৯)।",
    "হে আমার রব, আমার বুক প্রশস্ত কর। (সূরা তা-হা, আয়াত ২৫)।",
    "আমার সাফল্য শুধুমাত্র আল্লাহর কাছে। (সূরা হুদ, আয়াত ৮৮)।",
    "আল্লাহ সমস্ত কিছুর উপর ক্ষমতাশালী। (সূরা আল-বাকারাহ, আয়াত ২০)।",
    "বিশ্বাসীরা একে অপরের ভাই। (সূরা আল-হুজুরাত, আয়াত ১০)।",
    "সকলেই আল্লাহর দড়িতে দৃঢ়ভাবে ধরো। (সূরা আল-ইমরান, আয়াত ১০৩)।",
    "বলুন, হে আমার রব, আমাকে জ্ঞান বৃদ্ধি কর। (সূরা আল-আম্বিয়া, আয়াত ১১৪)।",
    "আল্লাহ ধৈর্যশীলদের সাথে আছেন। (সূরা আল-বাকারাহ, আয়াত ১৫৩)।",
    "আল্লাহ সৎকর্মকারীদের ভালোবাসেন। (সূরা আল-বাকারাহ, আয়াত ১৯৫)।",
    "আল্লাহ ক্ষমাশীল ও দয়ালু। (সূরা আল-বাকারাহ, আয়াত ১৯৯)।",
    "যে আল্লাহর ওপর নির্ভর করে, তিনি তার জন্য যথেষ্ট। (সূরা আত-তালাক, আয়াত ৩)।",
    "বলুন, তিনি আল্লাহ, এক। (সূরা আল-ইখলাস, আয়াত ১)।",
    "বলুন, আমি দিনের প্রভুর আশ্রয় চাই। (সূরা আল-ফালাক, আয়াত ১)।",
    "বলুন, আমি মানুষের রবের আশ্রয় চাই। (সূরা আন-নাস, আয়াত ১)।",
    "যখন আমার বান্দারা তোমাকে আমার ব্যাপারে জিজ্ঞাসা করবে, আমি নিকটবর্তী। (সূরা আল-বাকারাহ, আয়াত ১৮৬)।",
    "আমার রব দোয়ার শুনান। (সূরা ইব্রাহিম, আয়াত ৩৯)।",
    "হে আমাদের রব, আমাদের বুক প্রশস্ত কর। (সূরা আল-ইমরান, আয়াত ৮)।",
    "আল্লাহ তোমাদের ওপর প্রহরী। (সূরা আন-নিসা, আয়াত ১)।",
    "আল্লাহই সর্বশ্রেষ্ঠ পরিকল্পনাকারী। (সূরা আল-ইমরান, আয়াত ৫৪)।",
    "তিনি বিচার ও করুণা অধিকারী, এবং সৎকর্মকারীদের রক্ষাকর্তা। (সূরা ইউসুফ, আয়াত ৯২)।",
    "হে ঈমানদারগণ, ধৈর্য ও নামাজের মাধ্যমে সাহায্য চাও। (সূরা আল-বাকারাহ, আয়াত ৪৫)।",
    "আল্লাহর রহমত থেকে নিরাশ হও না। (সূরা ইউসুফ, আয়াত ৮৭)।",
    "তিনি তোমাদের জন্য পৃথিবীতে যা কিছু আছে সব সৃষ্টি করেছেন। (সূরা আল-বাকারাহ, আয়াত ২৯)।",
    "আল্লাহকে সেবা করো এবং তাকে কোন কিছু অংশীদার করো না। (সূরা আন-নিসা, আয়াত ৩৬)।",
    "ভালো এবং মন্দ সমান নয়। (সূরা ফুসসিলাত, আয়াত ৩৪)।",
    "আল্লাহ ন্যায্যতা ও কল্যাণ আদেশ দেন। (সূরা আল-নিসা, আয়াত ৯০)।",
    "যারা আমাদের পথে সংগ্রাম করে, তাদেরকে আমরা পথ দেখাব। (সূরা আল-আম্বিয়া, আয়াত ৬৯)।",
    "যখন ভুলে যাও, তোমার রবকে স্মরণ করো। (সূরা আল-কাহফ, আয়াত ২৪)।",
    "যদি আল্লাহ তোমাকে কষ্ট দেন, তার মতো আর কেউ তা দূর করতে পারে না। (সূরা আল-আনআম, আয়াত ১৭)।",
    "কোরআন স্মরণের জন্য সহজ করা হয়েছে। (সূরা আল-কাশশাফ, আয়াত ১৭)।",
    "আল্লাহর ওপর নির্ভর করো। (সূরা হুদ, আয়াত ৮৮)।",
    "হে ঈমানদারগণ, আল্লাহকে ভয় করো। (সূরা আল-ইমরান, আয়াত ১০২)।",
    "বিশ্বাসীরা তারা যারা আল্লাহর প্রতি বিশ্বাস স্থাপন করেছে। (সূরা আল-হুজুরাত, আয়াত ১৪)।",
    "আল্লাহর রহমত থেকে আশা ছেড়ো না। (সূরা আজ-যুমার, আয়াত ৫৩)।",
    "স্মরণ করো আমাকে, আমি তোমাদের স্মরণ করব। (সূরা আল-বাকারাহ, আয়াত ১৫২)।",
    "দুর্বল বা দুঃখিত হও না। (সূরা আল-ইমরান, আয়াত ১৩৯)।",
    "তুমি হয়তো কিছু অপছন্দ করবে, কিন্তু তা তোমার জন্য ভালো। (সূরা আল-বাকারাহ, আয়াত ২১৬)।",
    "অধর্মীদের মধ্যে হও না। (সূরা আল-আনআম, আয়াত ১৫১)।",
    "বলুন, হে আমার বান্দারা যারা নিজেদের বিরুদ্ধে অত্যাচার করেছে। (সূরা আজ-যুমার, আয়াত ৫৩)।",
    "হে আমাদের রব, আমরা নিজেদের প্রতি অন্যায় করেছি। (সূরা আল-আরাফ, আয়াত ২৩)।",
    "আল্লাহ কোনো জাতির অবস্থা পরিবর্তন করেন না যতক্ষণ না তারা নিজেদের পরিবর্তন করে। (সূরা আর-রূম, আয়াত ১১)।",
    "ধৈর্য ধারণ করো, এবং তোমার ধৈর্য আল্লাহর মাধ্যমে। (সূরা আন-নাহল, আয়াত ১২৭)।",
    "যখন তোমাদের সালাম দেয়া হয়, তখন তা প্রত্যুত্তর দাও। (সূরা আন-নিসা, আয়াত ৮৬)।",
    "আমরা পানি থেকে সব জীবিত সৃষ্টি করেছি। (সূরা আল-আনবিয়া, আয়াত ৩০)।",
    "নেশা অবস্থায় নামাজের কাছে যেও না। (সূরা আন-নিসা, আয়াত ৪৩)।",
    "আল্লাহ ন্যায্যতা আদেশ করেন। (সূরা আন-নিসা, আয়াত ৯০)।",
    "আমি তোমার কাছে ত্বরিত হলাম, হে আমার রব, তুমি সন্তুষ্ট হওয়ার জন্য। (সূরা তা-হা, আয়াত ৮৪)।",
    "আল্লাহর স্মরণে হৃদয় প্রশান্তি পায়। (সূরা আর-রুম, আয়াত ২৮)।",
    "নিশ্চয় কষ্টের সাথে সহজতা আছে। (সূরা আশ-শারহ, আয়াত ৫)।",
    "হে আমাদের রব, আমাদের ওপর ধৈর্য ঢাল। (সূরা আল-আনফাল, আয়াত ১২৬)।",
    "আর আত্মা ও যিনি তা সুষম করেছেন। (সূরা আশ-শামস, আয়াত ৭)।",
    "নিশ্চয় আমরা আল্লাহর, এবং নিশ্চয়ই আমরা তাঁরই কাছে প্রত্যাবর্তনকারী। (সূরা আল-বাকারাহ, আয়াত ১৫৬)।",
    "নিশ্চয় আমার রব নিকটবর্তী ও প্রার্থী দোয়াগ্রহীত। (সূরা হুদ, আয়াত ৬১)।",
    "শুধুমাত্র আল্লাহকে ভয় করে তাঁর বান্দাদের মধ্যে যারা জ্ঞানবান। (সূরা ফাতির, আয়াত ২৮)।",
    "সন্ধ্যা ও সকাল তোমরা যখন পৌছাও, আল্লাহকে মহিমান্বিত করো। (সূরা আর-রুম, আয়াত ১৭)।",
    "তোমার রব ক্ষমায় বিশাল। (সূরা আন-নাজিয়াত, আয়াত ৩২)।",
]


known_numbers = set()
bot = telebot.TeleBot(TELEGRAM_TOKEN)
session = requests.Session()

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "en-US,en;q=0.8",
    "Content-Type": "application/x-www-form-urlencoded",
    "Origin": BASE_URL,
    "Referer": LOGIN_URL,
}

def extract_otp(message):
    match = re.search(r"\b(\d{3}[- ]?\d{3}|\d{6})\b", message)
    if match:
        return match.group(1)
    return None

def login():
    logging.info("[*] Logging in...")
    payload = {"user": USERNAME, "password": PASSWORD}
    response = session.post(LOGIN_URL, headers=HEADERS, data=payload)
    soup = BeautifulSoup(response.text, "html.parser")
    if response.status_code == 200 and ("Logout" in soup.text or "Dashboard" in soup.text):
        logging.info("[✅] Login successful!")
        return True
    logging.error("[❌] Login failed!")
    return False

def get_all_numbers():
    logging.info("[*] Getting all numbers from today's SMS summary...")
    response = session.get(SMS_TODAY_URL, headers=HEADERS)
    soup = BeautifulSoup(response.text, "html.parser")
    numbers = []
    elements = soup.find_all(["table", "tr"])
    for element in elements:
        if element.name == "table":
            rows = element.find_all("tr")
            for row in rows[1:]:
                process_row(row, numbers)
        elif element.name == "tr":
            process_row(element, numbers)
    return numbers

def process_row(row, numbers):
    cols = row.find_all("td")
    if len(cols) >= 7:
        number = cols[0].text.strip()
        sender = cols[2].text.strip()
        if number and number not in [n[0] for n in numbers]:
            numbers.append((number, sender))
            logging.info(f"[+] Found number from {sender}: {number}")

def get_message_details(sender, receiver):
    logging.info(f"[*] Fetching detailed messages for {receiver}...")
    payload = {
        "det": "1",
        "sender": sender,
        "receiver": receiver,
        "opt": "shw_sms_tod"
    }
    response = session.get(DETAIL_SMS_URL, headers=HEADERS, params=payload)
    if response.status_code != 200:
        logging.error(f"[❌] Failed to fetch details for {receiver}. Status: {response.status_code}")
        return []
    soup = BeautifulSoup(response.text, "html.parser")
    container = soup.find("div", class_="selectionarealarge") or soup
    rows = container.select("table tr")
    messages = []
    for row in rows:
        cols = row.find_all("td")
        if len(cols) == 5:
            entry = {
                "datetime": cols[0].text.strip(),
                "range": cols[1].text.strip(),
                "sender": cols[2].text.strip(),
                "receiver": cols[3].text.strip(),
                "message": cols[4].text.strip()
            }
            messages.append(entry)
    return messages

def mask_number(number):
    # Show first 3 and last 2 characters, mask the rest
    if len(number) > 5:
        return number[:3] + '•' * (len(number) - 5) + number[-2:]
    return number  # Return unchanged if too short


def send_telegram_notification(number, sender, details):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    last_message = details[-1] if details else {}
    raw_msg = last_message.get('message', 'No message content').strip()

    if raw_msg.startswith("<#>"):
        raw_msg = raw_msg.replace("<#>", "", 1).lstrip()

    code = extract_otp(raw_msg) if details else None
    code_section = f"🔢 <b>OTP Code:</b> <code>{code}</code>\n" if code else ""
    country = guess_country(number)

    # Masked number here
    masked_number = mask_number(number)

    quote = random.choice(ISLAMIC_QUOTES)

    text = (
        f"🔔 NEW OTP DETECTED 🆕\n\n"
        f"<blockquote>🕰 Time: {timestamp}</blockquote>\n"\
        f"<blockquote>🌍 Country: {country}</blockquote>\n"
        f"<blockquote>📱 Service: {sender}</blockquote>\n"
        f"<blockquote>📞 Number: {masked_number}</blockquote>\n"
        f"<blockquote>{code_section}</blockquote>\n"
        f"<blockquote>✉️ Full Message:</blockquote>\n"
        f"<blockquote>{raw_msg}</blockquote>\n"
        f"<blockquote>📃 {quote}</blockquote>\n"
        f"<blockquote>👨‍💻 <i>Developed by:</i> @nextblacklist </blockquote>"
    )


    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("Join Main Channel", url="https://t.me/SH_EARNING_ZONE_BD"))

    for group_id in TELEGRAM_GROUP_IDS:
        try:
            bot.send_message(chat_id=group_id, text=text, parse_mode='HTML', reply_markup=markup, disable_web_page_preview=True)
            logging.info(f"[✓] Notification sent to group {group_id}")
        except Exception as e:
            logging.error(f"[✗] Failed to send to group {group_id}: {str(e)}")

def monitoring_loop():
    global known_numbers
    if not IGNORE_INITIAL_DATA:
        initial_numbers = get_all_numbers()
        known_numbers.update(initial_numbers)
        logging.info(f"[*] Initial numbers loaded: {len(known_numbers)} found")

    while True:
        try:
            current_numbers = get_all_numbers()
            new_numbers = [num for num in current_numbers if num not in known_numbers]
            if new_numbers:
                logging.info(f"[!] Found {len(new_numbers)} new numbers")
                for number, sender in new_numbers:
                    details = get_message_details(sender, number)
                    send_telegram_notification(number, sender, details)
                    known_numbers.add((number, sender))
            else:
                logging.info("[*] No new numbers found")
        except Exception as e:
            logging.warning(f"[⚠] Error during monitoring: {str(e)}")
        time.sleep(CHECK_INTERVAL)

def start_monitoring():
    if login():
        monitor_thread = Thread(target=monitoring_loop)
        monitor_thread.daemon = True
        monitor_thread.start()
        
        # Start the Telegram bot polling in a separate thread
        bot_thread = Thread(target=bot.infinity_polling)
        bot_thread.daemon = True
        bot_thread.start()
        logging.info("[*] Starting Telegram bot polling...")
    else:
        logging.error("[❌] Login failed, exiting.")

# Start the monitoring process only if all credentials are set
if not all([USERNAME, PASSWORD, TELEGRAM_TOKEN]):
    logging.error("Missing required environment variables (LIVESTATS_USERNAME, LIVESTATS_PASSWORD, TELEGRAM_TOKEN). Exiting.")
else:
    start_monitoring()

if __name__ == "__main__":
    # Get port from environment variables for hosting, default to 8080 for local testing
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

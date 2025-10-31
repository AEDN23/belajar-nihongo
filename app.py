from flask import Flask, render_template, request, jsonify
import random

app = Flask(__name__)

# ==========================================================
# DATASET LENGKAP HIRAGANA & KATAKANA
# ==========================================================

# 1. Huruf Dasar (Seion)
HIRAGANA_SEION = {
    'あ': 'a', 'い': 'i', 'う': 'u', 'え': 'e', 'お': 'o',
    'か': 'ka', 'き': 'ki', 'く': 'ku', 'け': 'ke', 'こ': 'ko',
    'さ': 'sa', 'し': 'shi', 'す': 'su', 'せ': 'se', 'そ': 'so',
    'た': 'ta', 'ち': 'chi', 'つ': 'tsu', 'て': 'te', 'と': 'to',
    'な': 'na', 'に': 'ni', 'ぬ': 'nu', 'ね': 'ne', 'の': 'no',
    'は': 'ha', 'ひ': 'hi', 'ふ': 'fu', 'へ': 'he', 'ほ': 'ho',
    'ま': 'ma', 'み': 'mi', 'む': 'mu', 'め': 'me', 'も': 'mo',
    'や': 'ya', 'ゆ': 'yu', 'よ': 'yo',
    'ら': 'ra', 'り': 'ri', 'る': 'ru', 'れ': 're', 'ろ': 'ro',
    'わ': 'wa', 'を': 'wo', 'ん': 'n',
}
KATAKANA_SEION = {k.replace('あ', 'ア'): v for k, v in HIRAGANA_SEION.items()}

# 2. Huruf Berubah (Dakuon - Tententen / Handakuon - Maru)
HIRAGANA_DAKUON = {
    'が': 'ga', 'ぎ': 'gi', 'ぐ': 'gu', 'げ': 'ge', 'ご': 'go',
    'ざ': 'za', 'じ': 'ji', 'ず': 'zu', 'ぜ': 'ze', 'ぞ': 'zo',
    'だ': 'da', 'ぢ': 'ji', 'づ': 'zu', 'で': 'de', 'ど': 'do',
    'ば': 'ba', 'び': 'bi', 'ぶ': 'bu', 'べ': 'be', 'ぼ': 'bo',
    'ぱ': 'pa', 'ぴ': 'pi', 'ぷ': 'pu', 'ぺ': 'pe', 'ぽ': 'po', # Handakuon
}
KATAKANA_DAKUON = {k.replace('が', 'ガ'): v for k, v in HIRAGANA_DAKUON.items()}

# 3. Huruf Gabungan (Yōon)
HIRAGANA_YOON = {
    'きゃ': 'kya', 'きゅ': 'kyu', 'きょ': 'kyo',
    'しゃ': 'sha', 'しゅ': 'shu', 'しょ': 'sho',
    'ちゃ': 'cha', 'ちゅ': 'chu', 'ちょ': 'cho',
    'にゃ': 'nya', 'にゅ': 'nyu', 'にょ': 'nyo',
    'ひゃ': 'hya', 'ひゅ': 'hyu', 'ひょ': 'hyo',
    'みゃ': 'mya', 'みゅ': 'myu', 'みょ': 'myo',
    'りゃ': 'rya', 'りゅ': 'ryu', 'りょ': 'ryo',
    # Yōon Dakuon
    'ぎゃ': 'gya', 'ぎゅ': 'gyu', 'ぎょ': 'gyo',
    'じゃ': 'ja', 'じゅ': 'ju', 'じょ': 'jo',
    'びゃ': 'bya', 'びゅ': 'byo', 'びょ': 'byo',
    # Yōon Handakuon
    'ぴゃ': 'pya', 'ぴゅ': 'pyu', 'ぴょ': 'pyo',
}
KATAKANA_YOON = {k.replace('きゃ', 'キャ'): v for k, v in HIRAGANA_YOON.items()}


# Gabungkan semua (Untuk Mode Mudah)
ALL_CHARS_HIRAGANA = {**HIRAGANA_SEION, **HIRAGANA_DAKUON, **HIRAGANA_YOON}
ALL_CHARS_KATAKANA = {**KATAKANA_SEION, **KATAKANA_DAKUON, **KATAKANA_YOON}
ALL_CHARS = {**ALL_CHARS_HIRAGANA, **ALL_CHARS_KATAKANA}


# Dataset Kata (Untuk Mode Sulit) - Romaji ditulis sambung
# Kunci: Huruf Jepang (Gabungan Hiragana/Katakana), Nilai: Romaji
WORD_DATASET = {
    "さかな": "sakana",      # Hiragana
    "えいが": "eiga",        # Hiragana (Dakuon)
    "せんせい": "sensei",    # Hiragana (Konsonan ganda N)
    "カメラ": "kamera",      # Katakana
    "コーヒー": "koohii",    # Katakana (Vokal panjang)
    "コンピューター": "konpyuutaa", # Katakana (Yōon, Vokal panjang, Konsonan Ganda N)
    "きっぷ": "kippu",       # Hiragana (Konsonan ganda Sokuon/tsu kecil)
    "がっこう": "gakkou",     # Hiragana (Dakuon, Sokuon, Vokal panjang)
    "ありがとう": "arigatou", # Hiragana
    "プレゼント": "purezento", # Katakana (Yōon, Dakuon)
    # Tambahkan lebih banyak kata untuk variasi
}

# ==========================================================
# LOGIKA GAME
# ==========================================================

def get_easy_question():
    """Mengambil satu karakter acak."""
    char, romaji = random.choice(list(ALL_CHARS.items()))
    
    char_type = "Hiragana" if char in ALL_CHARS_HIRAGANA else "Katakana"
    return char, romaji, char_type

def get_hard_question():
    """Mengambil satu kata acak."""
    char, romaji = random.choice(list(WORD_DATASET.items()))
    # Di Mode Sulit, jenisnya selalu "Kata"
    return char, romaji, "Kata"


@app.route('/')
def index():
    """Menampilkan halaman utama game."""
    return render_template('index.html')

@app.route('/new_question', methods=['POST'])
def new_question():
    """Endpoint untuk mendapatkan pertanyaan baru berdasarkan mode."""
    mode = request.json.get('mode', 'easy')
    
    if mode == 'hard':
        char, correct_romaji, char_type = get_hard_question()
    else: # Default ke 'easy'
        char, correct_romaji, char_type = get_easy_question()
        
    return jsonify({
        'character': char,
        'type': char_type,
        'correct_romaji': correct_romaji 
    })

@app.route('/check_answer', methods=['POST'])
def check_answer():
    """Endpoint untuk memeriksa jawaban pengguna."""
    data = request.get_json()
    user_input = data.get('input', '').lower().strip()
    correct_romaji = data.get('correct_romaji', '').lower().strip()
    
    # Mode keras/kata akan memiliki romaji yang lebih panjang dari 1 karakter
    is_hard_mode = len(correct_romaji) > 1 
    
    # Validasi jawaban
    is_correct = (user_input == correct_romaji)
    
    # Tambahkan detail untuk feedback (opsional)
    if not is_correct and is_hard_mode:
        feedback_message = f"Coba eja kata ini: {correct_romaji}"
    elif not is_correct:
        feedback_message = f"Coba eja huruf ini: {correct_romaji}"
    else:
        feedback_message = "Benar!"
        
    return jsonify({
        'is_correct': is_correct,
        'correct_answer': correct_romaji,
        'feedback_message': feedback_message
    })

if __name__ == '__main__':
    app.run(debug=True)
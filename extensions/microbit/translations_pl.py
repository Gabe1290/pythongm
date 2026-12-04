#!/usr/bin/env python3
"""Polish text for the micro:bit's auto-generated Blockly blocks.

Same shape as the other ``translations_<lang>.py`` modules: block label + tooltip per
action, the parameter labels, the drop-down labels of its events, and the labels of
its drop-down values. Identifiers a student types (image names, ``radio_number``,
``global.``) stay as they are. Polish letters (ą, ć, ę, ł, ń, ó, ś, ź, ż) are not
optional.
"""

ACTIONS = {
    "microbit_show_image": (
        "Pokaż obraz",
        "Pokaż obraz na diodach LED: nazwę (HEART, HAPPY, SAD, YES, NO, ARROW_N, "
        "SKULL…) albo pięć wierszy cyfr jasności, np. "
        "„09090:99999:99999:09990:00900”. Wyświetlanie trafia do kolejki."),
    "microbit_scroll_text": (
        "Przewiń tekst",
        "Przewiń tekst po wyświetlaczu LED. Umieść tekst w cudzysłowie (\"Cześć\"); "
        "inaczej minus lub plus zostanie odczytany jako działanie. Polskie litery "
        "wyświetlają się jako ?, jak na prawdziwej płytce."),
    "microbit_show_number": (
        "Pokaż liczbę",
        "Pokaż liczbę: jedna cyfra stoi w miejscu, dłuższa liczba się przewija"),
    "microbit_set_pixel": (
        "Zapal diodę",
        "Zapal od razu jedną diodę (x i y od 0 do 4, jasność od 0 do 9)"),
    "microbit_clear_display": (
        "Wyczyść wyświetlacz",
        "Zgaś wszystkie diody i porzuć wszystko, co czeka w kolejce"),
    "microbit_set_brightness": (
        "Jasność wyświetlacza",
        "Ogólna jasność diod, od 0 (ciemno) do 255 (pełna)"),
    "microbit_play_tone": (
        "Zagraj ton",
        "Wydaj dźwięk o danej częstotliwości przez podaną liczbę milisekund. "
        "Dźwięki trafiają do kolejki i grają jeden po drugim."),
    "microbit_play_melody": (
        "Zagraj melodię",
        "Zagraj wbudowaną melodię (DADADADUM, ENTERTAINER, PRELUDE, ODE, NYAN, "
        "POWER_UP…) albo własne nuty, np. „C4:4 E G C5:8 R:4” (nuta, oktawa, "
        ":czas trwania; R to pauza)."),
    "microbit_stop_sound": (
        "Zatrzymaj dźwięk",
        "Wycisz głośnik i porzuć dźwięki czekające w kolejce"),
    "microbit_radio_set_group": (
        "Ustaw grupę radiową",
        "Wybierz grupę radiową (0 do 255). Słyszą się tylko micro:bity z tej samej "
        "grupy; każda płytka zaczyna w grupie 0."),
    "microbit_radio_send": (
        "Wyślij wiadomość radiową",
        "Wyślij liczbę lub tekst do innych micro:bitów z tej samej grupy (nie do "
        "tego). Otrzymują zdarzenie „Odebrano wiadomość radiową”, z wartością w "
        "radio_number i radio_string. Umieść tekst w cudzysłowie; zostanie "
        "skrócony do 32 znaków."),
    "microbit_read_sensor": (
        "Odczytaj czujnik",
        "Odczytaj czujnik micro:bita do zmiennej tego obiektu (albo do zmiennej "
        "globalnej, jeśli nazwa zaczyna się od „global.”)"),
    "microbit_if_button": (
        "Jeśli przycisk wciśnięty",
        "Prawda, dopóki przycisk jest przytrzymany (A+B = oba)"),
    "microbit_if_gesture": (
        "Jeśli gest",
        "Prawda, dopóki płytka jest w tym geście lub położeniu"),
    "microbit_if_tilt": (
        "Jeśli przechylenie",
        "Porównaj oś akcelerometru (mili-g, od -2048 do 2048) z wartością"),
    "microbit_if_pixel": (
        "Jeśli jasność diody",
        "Porównaj jasność jednej diody (0 do 9) z wartością; domyślnie pytanie brzmi "
        "„czy się świeci?”"),
}

PARAMS = {
    "Image": "Obraz",
    "Hold (ms)": "Czas wyświetlania (ms)",
    "Text": "Tekst",
    "Delay per column (ms)": "Opóźnienie na kolumnę (ms)",
    "Number": "Liczba",
    "X (0-4)": "X (0-4)",
    "Y (0-4)": "Y (0-4)",
    "Brightness (0-9)": "Jasność (0-9)",
    "Brightness (0-255)": "Jasność (0-255)",
    "Frequency (Hz)": "Częstotliwość (Hz)",
    "Duration (ms)": "Czas trwania (ms)",
    "Melody": "Melodia",
    "Tempo (bpm)": "Tempo (bpm)",
    "Group (0-255)": "Grupa (0-255)",
    "Message": "Wiadomość",
    "Sensor": "Czujnik",
    "Variable": "Zmienna",
    "Button": "Przycisk",
    "Gesture": "Gest",
    "Axis": "Oś",
    "Comparison": "Porównanie",
    "Value": "Wartość",
}

EVENTS = {
    "microbit_button_a": "Przycisk A wciśnięty",
    "microbit_button_b": "Przycisk B wciśnięty",
    "microbit_button_ab": "Przyciski A+B wciśnięte",
    "microbit_logo_touched": "Logo dotknięte",
    "microbit_pin_0": "Pin 0 dotknięty",
    "microbit_pin_1": "Pin 1 dotknięty",
    "microbit_pin_2": "Pin 2 dotknięty",
    "microbit_gesture_shake": "Potrząśnięcie",
    "microbit_gesture_logo_up": "Logo do góry",
    "microbit_gesture_logo_down": "Logo do dołu",
    "microbit_gesture_tilt_left": "Przechylenie w lewo",
    "microbit_gesture_tilt_right": "Przechylenie w prawo",
    "microbit_gesture_screen_up": "Ekranem do góry",
    "microbit_gesture_screen_down": "Ekranem do dołu",
    "microbit_gesture_free_fall": "Spadek swobodny",
    "microbit_gesture_2g": "Wstrząs 2g",
    "microbit_gesture_3g": "Wstrząs 3g",
    "microbit_gesture_6g": "Wstrząs 6g",
    "microbit_gesture_8g": "Wstrząs 8g",
    "microbit_loud_sound": "Głośny dźwięk",
    "microbit_quiet_sound": "Cichy dźwięk",
    "microbit_display_done": "Wyświetlanie zakończone",
    "microbit_radio_received": "Odebrano wiadomość radiową",
    "microbit_sound_done": "Dźwięk zakończony",
}

CHOICES = {
    "ab": "A+B",
    "logo": "logo",
    "shake": "potrząśnięcie",
    "face up": "ekranem do góry",
    "face down": "ekranem do dołu",
    "freefall": "spadek swobodny",
    "accelerometer x": "akcelerometr x",
    "accelerometer y": "akcelerometr y",
    "accelerometer z": "akcelerometr z",
    "acceleration strength": "siła przyspieszenia",
    "compass heading": "kierunek kompasu",
    "light level": "poziom światła",
    "temperature": "temperatura",
    "sound level": "poziom dźwięku",
    "pin 0 analog": "pin 0 analogowy",
    "pin 1 analog": "pin 1 analogowy",
    "pin 2 analog": "pin 2 analogowy",
}
